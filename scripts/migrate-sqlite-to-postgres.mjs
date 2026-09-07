#!/usr/bin/env node

import path from 'node:path'
import process from 'node:process'
import Database from 'better-sqlite3'
import dotenv from 'dotenv'
import { Client } from 'pg'
import { applySchema } from '../src/db-schema.js'

dotenv.config()

const rootDir = process.cwd()
const sourcePath =
  process.env.MONITOR_SQLITE_SOURCE_PATH ||
  process.env.MONITOR_DB_PATH ||
  path.join(rootDir, 'runtime', 'health-center.db')
const targetDsn = process.env.MONITOR_PG_DSN
const targetDatabase = process.env.MONITOR_PG_DATABASE || 'newapi_monitor'

if (!targetDsn) {
  throw new Error('缺少 MONITOR_PG_DSN，无法执行 PostgreSQL 迁移')
}

const orderedTables = [
  'monitored_instances',
  'instance_sync_state',
  'instance_runtime',
  'instance_health_snapshots',
  'request_samples',
  'anomaly_events'
]

const tableColumns = {
  monitored_instances: [
    'id',
    'name',
    'base_url',
    'admin_user_id',
    'admin_access_token',
    'enabled',
    'poll_interval_sec',
    'tags_json',
    'created_at',
    'updated_at'
  ],
  instance_sync_state: ['instance_id', 'log_type', 'last_created_at', 'updated_at'],
  instance_runtime: [
    'instance_id',
    'last_status_check_at',
    'last_status_ok',
    'consecutive_status_failures',
    'last_error_message',
    'last_status_payload_json',
    'last_performance_payload_json',
    'last_uptime_payload_json',
    'updated_at'
  ],
  instance_health_snapshots: [
    'instance_id',
    'minute_ts',
    'check_count',
    'ok_count',
    'fail_count',
    'last_status_ok',
    'max_consecutive_failures',
    'last_error_message',
    'last_status_payload_json',
    'updated_at'
  ],
  request_samples: [
    'instance_id',
    'source_log_id',
    'log_type',
    'created_at',
    'minute_ts',
    'request_id',
    'upstream_request_id',
    'token_id',
    'token_name_masked',
    'channel_id',
    'channel_name',
    'group_name',
    'model_name',
    'use_time_seconds',
    'quota',
    'prompt_tokens',
    'completion_tokens',
    'status_code',
    'error_code',
    'error_type',
    'content_preview',
    'other_preview',
    'is_5xx',
    'is_429',
    'is_timeout',
    'inserted_at'
  ],
  anomaly_events: [
    'id',
    'open_key',
    'instance_id',
    'token_id',
    'token_name_masked',
    'anomaly_type',
    'status',
    'first_seen_at',
    'last_seen_at',
    'recovered_at',
    'channel_id',
    'channel_name',
    'group_name',
    'model_name',
    'latest_payload_json'
  ]
}

function chunk(items, size) {
  const result = []
  for (let index = 0; index < items.length; index += size) {
    result.push(items.slice(index, index + size))
  }
  return result
}

function buildAdminDsn(dsn) {
  const url = new URL(dsn)
  url.pathname = '/postgres'
  return url.toString()
}

async function ensureDatabaseExists() {
  const adminClient = new Client({ connectionString: buildAdminDsn(targetDsn) })
  await adminClient.connect()
  try {
    const existing = await adminClient.query('SELECT 1 FROM pg_database WHERE datname = $1', [targetDatabase])
    if (!existing.rowCount) {
      await adminClient.query(`CREATE DATABASE "${targetDatabase}"`)
    }
  } finally {
    await adminClient.end()
  }
}

async function rebuildManagedTables(client) {
  await client.query(
    'DROP TABLE IF EXISTS channel_health_snapshots, channel_inventory, anomaly_events, request_samples, instance_health_snapshots, instance_runtime, instance_sync_state, monitored_instances CASCADE'
  )
  await applySchema(client)
}

async function insertRows(client, tableName, columns, rows) {
  if (!rows.length) return
  for (const batch of chunk(rows, 200)) {
    const values = []
    const placeholders = batch.map((row, rowIndex) => {
      const offset = rowIndex * columns.length
      const columnPlaceholders = columns.map((column, columnIndex) => {
        values.push(row[column] ?? null)
        return `$${offset + columnIndex + 1}`
      })
      return `(${columnPlaceholders.join(', ')})`
    })

    await client.query(
      `INSERT INTO ${tableName} (${columns.join(', ')}) VALUES ${placeholders.join(', ')}`,
      values
    )
  }
}

async function countPgRows(client, tableName) {
  const result = await client.query(`SELECT COUNT(*)::int AS count FROM ${tableName}`)
  return Number(result.rows[0]?.count || 0)
}

function countSqliteRows(sqlite, tableName) {
  return Number(sqlite.prepare(`SELECT COUNT(*) AS count FROM ${tableName}`).get().count || 0)
}

async function main() {
  console.log(`SQLite 源库: ${sourcePath}`)
  console.log(`PostgreSQL 目标库: ${targetDatabase}`)

  const sqlite = new Database(sourcePath, {
    readonly: true,
    fileMustExist: true
  })

  await ensureDatabaseExists()

  const client = new Client({ connectionString: targetDsn })
  await client.connect()

  try {
    await rebuildManagedTables(client)

    const sourceCounts = {}
    for (const tableName of orderedTables) {
      sourceCounts[tableName] = countSqliteRows(sqlite, tableName)
    }

    await client.query('BEGIN')
    try {
      for (const tableName of orderedTables) {
        const columns = tableColumns[tableName]
        const rows = sqlite.prepare(`SELECT ${columns.join(', ')} FROM ${tableName}`).all()
        await insertRows(client, tableName, columns, rows)
      }
      await client.query('COMMIT')
    } catch (error) {
      await client.query('ROLLBACK')
      throw error
    }

    const targetCounts = {}
    for (const tableName of orderedTables) {
      targetCounts[tableName] = await countPgRows(client, tableName)
    }

    console.log('迁移完成，计数对比:')
    for (const tableName of orderedTables) {
      console.log(`${tableName}: sqlite=${sourceCounts[tableName]} postgres=${targetCounts[tableName]}`)
    }
  } finally {
    sqlite.close()
    await client.end()
  }
}

main().catch((error) => {
  console.error('迁移失败:', error)
  process.exit(1)
})
