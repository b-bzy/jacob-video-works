/**
 * Excalidraw 编辑器 · Host 半边
 * 只做一件事：给客户端提供「把画布写回 .excalidraw 文件」的本地接口。
 * 客户端在侧边栏里改完，POST 到这里，由 Node 侧写盘（浏览器写不了本机文件）。
 * @module @local/excalidraw-editor
 */
import { writeFile } from 'node:fs/promises'
import { fileURLToPath } from 'node:url'
import { isAbsolute, resolve, extname } from 'node:path'

export const inject = ['webServer']

function readBody(req) {
  return new Promise((resolvePromise, reject) => {
    const chunks = []
    let size = 0
    req.on('data', (chunk) => {
      size += chunk.length
      if (size > 64 * 1024 * 1024) reject(new Error('请求体过大'))
      else chunks.push(chunk)
    })
    req.on('end', () => resolvePromise(Buffer.concat(chunks).toString('utf8')))
    req.on('error', reject)
  })
}

function send(res, code, payload) {
  res.writeHead(code, { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' })
  res.end(JSON.stringify(payload))
}

function resolveTarget(address, root) {
  if (!address) throw new Error('缺少 address')
  if (address.startsWith('file://')) return fileURLToPath(address)
  if (isAbsolute(address)) return address
  if (root) return resolve(root, address)
  throw new Error(`无法解析路径：${address}`)
}

export function apply(ctx) {
  const root = ''
  const auth = 'required'

  ctx.effect(() => ctx.webServer.register({
    kind: 'exact',
    path: '/plugin/excalidraw/save',
    auth,
    handler: async (req, res) => {
      try {
        if (req.method !== 'POST') return send(res, 405, { ok: false, error: '只支持 POST' })
        const body = JSON.parse(await readBody(req))
        const target = resolveTarget(body.address || body.path, root)
        if (extname(target) !== '.excalidraw') {
          return send(res, 400, { ok: false, error: `只允许写 .excalidraw：${target}` })
        }
        if (!body.scene || !Array.isArray(body.scene.elements)) {
          return send(res, 400, { ok: false, error: 'scene 结构不合法' })
        }
        const text = JSON.stringify(body.scene, null, 2)
        await writeFile(target, text, 'utf8')
        send(res, 200, { ok: true, path: target, bytes: Buffer.byteLength(text) })
      } catch (error) {
        send(res, 400, { ok: false, error: error && error.message ? error.message : String(error) })
      }
    },
  }), 'excalidraw-editor: save route')
}
