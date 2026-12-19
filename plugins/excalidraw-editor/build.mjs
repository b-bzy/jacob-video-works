import { build } from 'esbuild';
import { readFile, writeFile } from 'node:fs/promises';

await build({
  entryPoints: ['src/app.jsx'],
  bundle: true,
  format: 'cjs',
  platform: 'browser',
  target: ['es2020'],
  jsx: 'automatic',
  loader: { '.css': 'text' },
  conditions: ['production', 'import', 'default'],
  define: {
    'process.env.NODE_ENV': '"production"',
    'process.env.NODE_ENV_MODE': '"production"',
  },
  minify: true,
  legalComments: 'none',
  outfile: 'dist/bundle.js',
  logLevel: 'info',
});

const bundle = (await readFile('dist/bundle.js', 'utf8')).replace(/<\/script>/g, '<\\/script>');

const header = `// Excalidraw 编辑器（侧边栏内嵌可编辑画布）——由 build.mjs 生成，勿手改。
// 结构：宿主 React 渲染外层容器，内联的 Excalidraw 自带一份 React/ReactDOM 渲染进容器，
// 保存时 POST 到 Host 半边 /plugin/excalidraw/save 由 Node 侧写盘。
window.__ModuleLoader__.load({
  id: '@local/excalidraw-editor',
  factory(require) {
    const React = require('react');
    const h = React.createElement;
    const BODY_ID = '@local/excalidraw-editor/body';

    const moduleShim = { exports: {} };
    (function (module, exports) {
`;

const footer = `
    })(moduleShim, moduleShim.exports);
    const app = moduleShim.exports;
    const STATUS = { padding: 24, color: 'var(--dsw-alias-text-secondary, #888)', fontSize: 13, lineHeight: 1.7 };

    function textOf(content) {
      if (!content) return '';
      if (content.kind === 'text') return String(content.text == null ? '' : content.text);
      if (content.kind === 'bytes') {
        const d = content.data;
        if (typeof d === 'string') return d;
        if (!d) return '';
        try {
          const u8 = d instanceof Uint8Array ? d : new Uint8Array(d);
          return new TextDecoder('utf-8').decode(u8);
        } catch (error) { return ''; }
      }
      return '';
    }

    function parseScene(content) {
      const raw = textOf(content);
      if (!raw) return null;
      try {
        const json = JSON.parse(raw);
        if (json && Array.isArray(json.elements)) return json;
      } catch (error) { /* 非 JSON */ }
      return null;
    }

    function EditorBody(props) {
      const content = props.content;
      const scene = React.useMemo(() => parseScene(content), [content]);
      const hostRef = React.useRef(null);

      React.useEffect(() => {
        if (!scene || !hostRef.current) return undefined;
        return app.mount(hostRef.current, {
          scene,
          address: props.resourceAddress,
        });
      }, [scene, props.resourceAddress]);

      if (!content) return h('p', { style: STATUS }, '加载中…');
      if (!scene) {
        return h('div', { style: STATUS },
          h('p', null, '无法解析该 .excalidraw 文件。'),
          h('p', null, '可能是损坏的文件，或不是 Excalidraw 场景 JSON（旧版 files 字段缺失时会这样）。'));
      }
      return h('div', {
        ref: hostRef,
        style: { width: '100%', height: '100%', position: 'relative', overflow: 'hidden' },
      });
    }

    return {
      inject: ['documentPreviews', 'slots'],
      apply(ctx) {
        ctx.effect(() => ctx.documentPreviews.register({
          id: BODY_ID,
          extensions: ['excalidraw'],
          binaryExtensions: [],
          priority: 'extension',
          title: () => 'Excalidraw 编辑器',
          loading: 'bytes-complete',
          wrap: false,
        }), 'excalidraw-editor: definition');
        ctx.effect(() => ctx.slots.inject('sidebar.right.tab.document', () => ctx.slots.register(
          { name: 'sidebar.right.tab.document', key: BODY_ID },
          EditorBody,
        )), 'excalidraw-editor: body');
      },
    };
  },
});
`;

await writeFile('client.js', header + bundle + footer, 'utf8');
const size = (await readFile('client.js')).length;
console.log('built client.js:', (size / 1024 / 1024).toFixed(2) + 'MB');
