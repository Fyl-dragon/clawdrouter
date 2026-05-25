#!/usr/bin/env node

import fs from "node:fs";
import path from "node:path";

const DEFAULT_ENDPOINT = "https://api.clawdrouter.com/v1/chat/completions";

const HELP_TEXT = `
Usage:
  node scripts/test_gemini_pt_concurrency.mjs --api-key <key> [options]

Required:
  --api-key                 ClawdRouter API key, or set CLAWDROUTER_API_KEY

Optional:
  --endpoint                Chat Completions endpoint, default: ${DEFAULT_ENDPOINT}
  --model                   Model name, default: gemini-3.1-pro-preview
  --prompt                  Inline prompt text
  --prompt-file             Load prompt from a local file
  --target-input-tokens     Auto-expand prompt near this input token count
  --token-tolerance         Allowed gap around target-input-tokens, default: 60
  --max-output-tokens       Max completion tokens, default: 32
  --temperature             Sampling temperature, default: 0
  --timeout-ms              Per request timeout in ms, default: 120000
  --gsu                     Purchased GSU count, default: 5
  --pt-per-gsu              Input PT tokens per second per GSU, default: 500
  --concurrency-start       Ramp start concurrency, default: 1
  --concurrency-max         Ramp max concurrency, default: 16
  --step                    Ramp step before binary search, default: 2
  --requests-per-level      Fixed request count for each level
  --requests-multiplier     Used when requests-per-level is unset, default: 4
  --cooldown-ms             Wait time between levels, default: 1500
  --success-threshold       Minimum success rate for a stable level, default: 1
  --json                    Print final summary JSON
  --help                    Show this help

Examples:
  node scripts/test_gemini_pt_concurrency.mjs \\
    --api-key "sk-..." \\
    --gsu 5 \\
    --target-input-tokens 2500 \\
    --max-output-tokens 16 \\
    --concurrency-max 12 \\
    --requests-per-level 20
`;

function parseArgs(argv) {
  const args = {};
  for (let i = 0; i < argv.length; i += 1) {
    const token = argv[i];
    if (!token.startsWith("--")) {
      continue;
    }

    const eqIndex = token.indexOf("=");
    if (eqIndex !== -1) {
      args[token.slice(2, eqIndex)] = token.slice(eqIndex + 1);
      continue;
    }

    const key = token.slice(2);
    const next = argv[i + 1];
    if (!next || next.startsWith("--")) {
      args[key] = true;
      continue;
    }

    args[key] = next;
    i += 1;
  }
  return args;
}

function getString(args, key, fallback) {
  const value = args[key];
  if (value === undefined || value === true || value === "") {
    return fallback;
  }
  return String(value);
}

function getNumber(args, key, fallback) {
  const raw = args[key];
  if (raw === undefined || raw === true || raw === "") {
    return fallback;
  }
  const value = Number(raw);
  if (!Number.isFinite(value)) {
    throw new Error(`Invalid number for --${key}: ${raw}`);
  }
  return value;
}

function clampInt(value, min) {
  return Math.max(min, Math.floor(value));
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function shortError(text) {
  if (!text) {
    return "";
  }
  return text.replace(/\s+/g, " ").slice(0, 240);
}

function nowIso() {
  return new Date().toISOString();
}

function formatDurationMs(ms) {
  if (ms < 1000) {
    return `${ms.toFixed(0)}ms`;
  }
  return `${(ms / 1000).toFixed(1)}s`;
}

function average(values) {
  if (!values.length) {
    return 0;
  }
  return values.reduce((sum, value) => sum + value, 0) / values.length;
}

function percentile(sortedValues, ratio) {
  if (!sortedValues.length) {
    return 0;
  }
  const index = Math.min(
    sortedValues.length - 1,
    Math.max(0, Math.ceil(sortedValues.length * ratio) - 1),
  );
  return sortedValues[index];
}

function buildPrompt(config) {
  if (config.promptFile) {
    return fs.readFileSync(path.resolve(config.promptFile), "utf8");
  }

  if (config.prompt) {
    return config.prompt;
  }

  return [
    "You are part of a throughput stress test for gemini-3.1-pro-preview.",
    "Read the entire context carefully.",
    "Reply with exactly 2 very short bullet points and no extra commentary.",
  ].join(" ");
}

function buildLongContextChunk(index) {
  return [
    `Long context block ${index}.`,
    "This paragraph is intentionally repetitive to simulate a high token input request.",
    "It contains routing assumptions, operational notes, billing constraints, retry expectations, concurrency observations, and artificial workload padding.",
    "Treat every line as relevant context for the final concise answer.",
    "Do not skip details even when the content appears redundant during the stress test.",
  ].join(" ");
}

function buildMessages(prompt) {
  return [
    {
      role: "user",
      content: prompt,
    },
  ];
}

function buildRequestBody(config, prompt, override = {}) {
  return {
    model: config.model,
    messages: buildMessages(prompt),
    temperature: config.temperature,
    max_tokens: override.maxTokens ?? config.maxOutputTokens,
    stream: false,
    stream_options: {
      include_usage: true,
    },
  };
}

function normalizeUsage(usage) {
  if (!usage) {
    return {
      promptTokenCount: 0,
      candidatesTokenCount: 0,
      thoughtsTokenCount: 0,
      totalTokenCount: 0,
      weightedPtTokens: 0,
    };
  }

  const promptTokenCount = Number(
    usage.prompt_tokens ||
      usage.promptTokens ||
      usage.input_tokens ||
      usage.inputTokens ||
      0,
  );
  const candidatesTokenCount = Number(
    usage.completion_tokens ||
      usage.completionTokens ||
      usage.output_tokens ||
      usage.outputTokens ||
      0,
  );
  const thoughtsTokenCount = Number(
    usage.reasoning_tokens ||
      usage.reasoningTokens ||
      0,
  );
  const totalTokenCount = Number(
    usage.total_tokens ||
      usage.totalTokens ||
      promptTokenCount + candidatesTokenCount + thoughtsTokenCount,
  );

  const weightedPtTokens =
    promptTokenCount + (candidatesTokenCount + thoughtsTokenCount) * 6;

  return {
    promptTokenCount,
    candidatesTokenCount,
    thoughtsTokenCount,
    totalTokenCount,
    weightedPtTokens,
  };
}

function extractOutputText(json) {
  const content = json?.choices?.[0]?.message?.content;
  if (typeof content === "string") {
    return content;
  }
  if (Array.isArray(content)) {
    return content
      .map((item) => item?.text || "")
      .filter(Boolean)
      .join("");
  }
  return "";
}

async function postJson(url, headers, bodyText, timeoutMs) {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), timeoutMs);

  try {
    const response = await fetch(url, {
      method: "POST",
      headers,
      body: bodyText,
      signal: controller.signal,
    });

    const rawText = await response.text();
    let json = null;
    try {
      json = rawText ? JSON.parse(rawText) : null;
    } catch {
      json = null;
    }

    return { response, rawText, json };
  } finally {
    clearTimeout(timeout);
  }
}

async function sendOneRequest(runtime, override = {}) {
  const startedAt = performance.now();
  const bodyText = JSON.stringify(
    buildRequestBody(runtime.config, runtime.prompt, override),
  );

  try {
    const { response, rawText, json } = await postJson(
      runtime.config.endpoint,
      {
        authorization: `Bearer ${runtime.config.apiKey}`,
        "content-type": "application/json",
      },
      bodyText,
      runtime.config.timeoutMs,
    );

    const elapsedMs = performance.now() - startedAt;
    const usage = normalizeUsage(json?.usage);
    const outputText = extractOutputText(json);

    return {
      ok: response.ok,
      status: response.status,
      elapsedMs,
      usage,
      outputPreview: outputText.slice(0, 120),
      error: response.ok
        ? ""
        : shortError(json?.error?.message || json?.message || rawText),
      rawText: response.ok ? "" : rawText.slice(0, 400),
    };
  } catch (error) {
    const elapsedMs = performance.now() - startedAt;
    const isAbort = error?.name === "AbortError";
    return {
      ok: false,
      status: isAbort ? 408 : 0,
      elapsedMs,
      usage: normalizeUsage(null),
      outputPreview: "",
      error: isAbort
        ? `timeout after ${runtime.config.timeoutMs} ms`
        : shortError(error?.message || String(error)),
      rawText: "",
    };
  }
}

async function measurePromptTokens(runtime, prompt) {
  const startedAt = performance.now();
  const bodyText = JSON.stringify(
    buildRequestBody(runtime.config, prompt, { maxTokens: 1 }),
  );

  try {
    const { response, rawText, json } = await postJson(
      runtime.config.endpoint,
      {
        authorization: `Bearer ${runtime.config.apiKey}`,
        "content-type": "application/json",
      },
      bodyText,
      runtime.config.timeoutMs,
    );

    if (!response.ok) {
      throw new Error(json?.error?.message || rawText || `status ${response.status}`);
    }

    const usage = normalizeUsage(json?.usage);
    if (!usage.promptTokenCount) {
      throw new Error("Response did not include usage.prompt_tokens.");
    }

    return {
      prompt,
      promptTokenCount: usage.promptTokenCount,
      elapsedMs: performance.now() - startedAt,
    };
  } catch (error) {
    throw new Error(`Prompt token calibration failed: ${shortError(error?.message || String(error))}`);
  }
}

async function expandPromptToTargetTokens(runtime, basePrompt) {
  const target = runtime.config.targetInputTokens;

  if (!target) {
    const measured = await measurePromptTokens(runtime, basePrompt);
    return measured;
  }

  const tolerance = runtime.config.tokenTolerance;
  let prompt = basePrompt;
  let measured = await measurePromptTokens(runtime, prompt);

  if (
    measured.promptTokenCount >= target - tolerance &&
    measured.promptTokenCount <= target + tolerance
  ) {
    return measured;
  }

  let chunkIndex = 1;
  while (measured.promptTokenCount < target - tolerance) {
    prompt += `\n\n${buildLongContextChunk(chunkIndex)}`;
    measured = await measurePromptTokens(runtime, prompt);
    chunkIndex += 1;

    if (chunkIndex > 3000) {
      throw new Error("Prompt expansion exceeded safe loop limit.");
    }
  }

  if (measured.promptTokenCount <= target + tolerance) {
    return measured;
  }

  let low = 0;
  let high = chunkIndex - 1;
  let best = measured;

  while (low <= high) {
    const mid = Math.floor((low + high) / 2);
    const chunks = Array.from({ length: mid }, (_, idx) =>
      buildLongContextChunk(idx + 1),
    ).join("\n\n");
    const candidatePrompt = chunks ? `${basePrompt}\n\n${chunks}` : basePrompt;
    const candidate = await measurePromptTokens(runtime, candidatePrompt);

    if (
      Math.abs(candidate.promptTokenCount - target) <
      Math.abs(best.promptTokenCount - target)
    ) {
      best = candidate;
    }

    if (candidate.promptTokenCount < target - tolerance) {
      low = mid + 1;
      continue;
    }

    if (candidate.promptTokenCount > target + tolerance) {
      high = mid - 1;
      continue;
    }

    return candidate;
  }

  return best;
}

function summarizeLevel(level, requestCount, wallMs, results) {
  const successCount = results.filter((item) => item.ok).length;
  const status429Count = results.filter((item) => item.status === 429).length;
  const timeoutCount = results.filter((item) => item.status === 408).length;
  const zeroStatusCount = results.filter((item) => item.status === 0).length;
  const otherFailureCount =
    requestCount - successCount - status429Count - timeoutCount - zeroStatusCount;

  const latencies = results.map((item) => item.elapsedMs).sort((a, b) => a - b);
  const p50LatencyMs = percentile(latencies, 0.5);
  const p95LatencyMs = percentile(latencies, 0.95);
  const avgLatencyMs = average(latencies);

  const usageTotals = results.reduce(
    (acc, item) => {
      acc.promptTokenCount += item.usage.promptTokenCount;
      acc.candidatesTokenCount += item.usage.candidatesTokenCount;
      acc.thoughtsTokenCount += item.usage.thoughtsTokenCount;
      acc.totalTokenCount += item.usage.totalTokenCount;
      acc.weightedPtTokens += item.usage.weightedPtTokens;
      return acc;
    },
    {
      promptTokenCount: 0,
      candidatesTokenCount: 0,
      thoughtsTokenCount: 0,
      totalTokenCount: 0,
      weightedPtTokens: 0,
    },
  );

  return {
    level,
    requestCount,
    wallMs,
    successCount,
    successRate: requestCount > 0 ? successCount / requestCount : 0,
    status429Count,
    timeoutCount,
    zeroStatusCount,
    otherFailureCount,
    avgLatencyMs,
    p50LatencyMs,
    p95LatencyMs,
    requestsPerSecond: wallMs > 0 ? requestCount / (wallMs / 1000) : 0,
    weightedPtTokensPerSecond:
      wallMs > 0 ? usageTotals.weightedPtTokens / (wallMs / 1000) : 0,
    usageTotals,
    avgWeightedPtTokens:
      successCount > 0 ? usageTotals.weightedPtTokens / successCount : 0,
    sampleError: results.find((item) => !item.ok)?.error || "",
  };
}

function isStable(summary, config) {
  return (
    summary.successRate >= config.successThreshold &&
    summary.status429Count === 0 &&
    summary.timeoutCount === 0 &&
    summary.zeroStatusCount === 0 &&
    summary.otherFailureCount === 0
  );
}

async function runLevel(runtime, level) {
  const requestCount =
    runtime.config.requestsPerLevel ||
    Math.max(level * runtime.config.requestsMultiplier, level);
  const results = [];
  let cursor = 0;
  let completed = 0;
  const startedAt = performance.now();

  console.log(
    `[${nowIso()}] start level=${level} | workers=${level} | requests=${requestCount}`,
  );

  async function worker() {
    while (true) {
      const current = cursor;
      cursor += 1;
      if (current >= requestCount) {
        return;
      }
      const result = await sendOneRequest(runtime);
      results.push(result);
      completed += 1;

      if (
        completed === requestCount ||
        completed % Math.max(1, Math.floor(requestCount / 4)) === 0
      ) {
        console.log(
          `[${nowIso()}] progress level=${level} | completed=${completed}/${requestCount} | elapsed=${formatDurationMs(performance.now() - startedAt)}`,
        );
      }
    }
  }

  await Promise.all(Array.from({ length: level }, () => worker()));
  return summarizeLevel(level, requestCount, performance.now() - startedAt, results);
}

function printLevelSummary(summary, config) {
  const stableText = isStable(summary, config) ? "stable" : "unstable";
  console.log(
    [
      `level=${summary.level}`,
      `status=${stableText}`,
      `success=${summary.successCount}/${summary.requestCount}`,
      `429=${summary.status429Count}`,
      `timeout=${summary.timeoutCount}`,
      `other_fail=${summary.zeroStatusCount + summary.otherFailureCount}`,
      `avg=${summary.avgLatencyMs.toFixed(0)}ms`,
      `p95=${summary.p95LatencyMs.toFixed(0)}ms`,
      `input_tps=${summary.usageTotals.promptTokenCount > 0 ? (summary.usageTotals.promptTokenCount / (summary.wallMs / 1000)).toFixed(1) : "0.0"}`,
      `pt_tps=${summary.weightedPtTokensPerSecond.toFixed(1)}`,
      `rps=${summary.requestsPerSecond.toFixed(2)}`,
    ].join(" | "),
  );

  if (summary.sampleError) {
    console.log(`  sample_error=${summary.sampleError}`);
  }
}

function printPreflight(runtime, warmup) {
  const inputBudgetPerSecond = runtime.config.gsu * runtime.config.ptPerGsu;
  console.log(`started_at=${nowIso()}`);
  console.log(`endpoint=${runtime.config.endpoint}`);
  console.log(`model=${runtime.config.model}`);
  console.log(`gsu=${runtime.config.gsu} | input_pt_budget_per_second=${inputBudgetPerSecond}`);
  console.log(
    `prompt_chars=${runtime.prompt.length} | prompt_tokens=${runtime.promptTokenCount} | max_output_tokens=${runtime.config.maxOutputTokens}`,
  );
  console.log(
    `warmup_latency=${warmup.elapsedMs.toFixed(0)}ms | warmup_prompt_tokens=${warmup.usage.promptTokenCount} | warmup_weighted_pt_tokens=${warmup.usage.weightedPtTokens}`,
  );

  if (warmup.usage.promptTokenCount > 0 && warmup.elapsedMs > 0) {
    const throughputBoundRps = inputBudgetPerSecond / warmup.usage.promptTokenCount;
    const roughConcurrencyHint = throughputBoundRps * (warmup.elapsedMs / 1000);
    console.log(`rough_input_bound_rps=${throughputBoundRps.toFixed(2)}`);
    console.log(`rough_concurrency_hint=${roughConcurrencyHint.toFixed(2)}`);
  }
}

async function probe(runtime) {
  const summaries = [];
  let lastStable = 0;
  let firstUnstable = null;
  let current = runtime.config.concurrencyStart;

  while (current <= runtime.config.concurrencyMax) {
    const summary = await runLevel(runtime, current);
    summaries.push(summary);
    printLevelSummary(summary, runtime.config);

    if (isStable(summary, runtime.config)) {
      lastStable = current;
      current += runtime.config.step;
      if (current <= runtime.config.concurrencyMax) {
        await sleep(runtime.config.cooldownMs);
      }
      continue;
    }

    firstUnstable = current;
    break;
  }

  if (firstUnstable === null) {
    return { bestStable: lastStable, firstUnstable: null, summaries };
  }

  let low = lastStable;
  let high = firstUnstable;

  while (high - low > 1) {
    const mid = low === 0 ? 1 : Math.floor((low + high) / 2);
    const alreadyRan = summaries.find((item) => item.level === mid);
    const summary = alreadyRan || (await runLevel(runtime, mid));

    if (!alreadyRan) {
      summaries.push(summary);
      printLevelSummary(summary, runtime.config);
    }

    if (isStable(summary, runtime.config)) {
      low = mid;
    } else {
      high = mid;
    }

    if (high - low > 1) {
      await sleep(runtime.config.cooldownMs);
    }
  }

  summaries.sort((a, b) => a.level - b.level);
  return { bestStable: low, firstUnstable: high, summaries };
}

function normalizeConfig(args) {
  const config = {
    apiKey: getString(args, "api-key", process.env.CLAWDROUTER_API_KEY || ""),
    endpoint: getString(args, "endpoint", DEFAULT_ENDPOINT),
    model: getString(args, "model", "gemini-3.1-pro-preview"),
    prompt: getString(args, "prompt", ""),
    promptFile: getString(args, "prompt-file", ""),
    targetInputTokens:
      args["target-input-tokens"] === undefined
        ? 2500
        : clampInt(getNumber(args, "target-input-tokens", 2500), 1),
    tokenTolerance: clampInt(getNumber(args, "token-tolerance", 60), 1),
    maxOutputTokens: clampInt(getNumber(args, "max-output-tokens", 32), 1),
    temperature: getNumber(args, "temperature", 0),
    timeoutMs: clampInt(getNumber(args, "timeout-ms", 120000), 1000),
    gsu: clampInt(getNumber(args, "gsu", 5), 1),
    ptPerGsu: clampInt(getNumber(args, "pt-per-gsu", 500), 1),
    concurrencyStart: clampInt(getNumber(args, "concurrency-start", 1), 1),
    concurrencyMax: clampInt(getNumber(args, "concurrency-max", 16), 1),
    step: clampInt(getNumber(args, "step", 2), 1),
    requestsPerLevel:
      args["requests-per-level"] === undefined
        ? 0
        : clampInt(getNumber(args, "requests-per-level", 0), 1),
    requestsMultiplier: clampInt(
      getNumber(args, "requests-multiplier", 4),
      1,
    ),
    cooldownMs: clampInt(getNumber(args, "cooldown-ms", 1500), 0),
    successThreshold: getNumber(args, "success-threshold", 1),
    json: Boolean(args.json),
  };

  if (!config.apiKey) {
    throw new Error("Missing API key. Use --api-key or CLAWDROUTER_API_KEY.");
  }
  if (config.concurrencyStart > config.concurrencyMax) {
    throw new Error("--concurrency-start must be <= --concurrency-max.");
  }
  if (config.successThreshold <= 0 || config.successThreshold > 1) {
    throw new Error("--success-threshold must be between 0 and 1.");
  }
  if (config.prompt && config.promptFile) {
    throw new Error("Use either --prompt or --prompt-file, not both.");
  }

  return config;
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  if (args.help) {
    console.log(HELP_TEXT.trim());
    return;
  }

  const config = normalizeConfig(args);
  const runtime = {
    config,
    prompt: "",
    promptTokenCount: 0,
  };

  const basePrompt = buildPrompt(config);
  console.log(`[${nowIso()}] calibrating prompt size...`);
  const expanded = await expandPromptToTargetTokens(runtime, basePrompt);
  runtime.prompt = expanded.prompt;
  runtime.promptTokenCount = expanded.promptTokenCount;
  console.log(
    `[${nowIso()}] prompt calibrated | prompt_tokens=${runtime.promptTokenCount}`,
  );

  console.log(`[${nowIso()}] running warm-up request...`);
  const warmup = await sendOneRequest(runtime);
  if (!warmup.ok) {
    console.error("Warm-up request failed.");
    console.error(`status=${warmup.status}`);
    if (warmup.error) {
      console.error(`error=${warmup.error}`);
    }
    process.exitCode = 1;
    return;
  }

  printPreflight(runtime, warmup);
  const result = await probe(runtime);

  console.log("");
  console.log(`best_stable_concurrency=${result.bestStable}`);
  if (result.firstUnstable !== null) {
    console.log(`first_unstable_concurrency=${result.firstUnstable}`);
  } else {
    console.log("first_unstable_concurrency=not_found_within_range");
  }

  if (config.json) {
    console.log("");
    console.log(
      JSON.stringify(
        {
          startedAt: nowIso(),
          config: {
            endpoint: config.endpoint,
            model: config.model,
            gsu: config.gsu,
            ptPerGsu: config.ptPerGsu,
            promptTokenCount: runtime.promptTokenCount,
            targetInputTokens: config.targetInputTokens,
            maxOutputTokens: config.maxOutputTokens,
            temperature: config.temperature,
            timeoutMs: config.timeoutMs,
            concurrencyStart: config.concurrencyStart,
            concurrencyMax: config.concurrencyMax,
            step: config.step,
            requestsPerLevel: config.requestsPerLevel || null,
            requestsMultiplier: config.requestsMultiplier,
            successThreshold: config.successThreshold,
          },
          warmup: {
            elapsedMs: warmup.elapsedMs,
            usage: warmup.usage,
            outputPreview: warmup.outputPreview,
          },
          bestStable: result.bestStable,
          firstUnstable: result.firstUnstable,
          summaries: result.summaries,
        },
        null,
        2,
      ),
    );
  }
}

main().catch((error) => {
  console.error(shortError(error?.stack || error?.message || String(error)));
  process.exitCode = 1;
});
