// Excalidraw 画布预览：把 .excalidraw 场景 JSON 渲染成只读 SVG 画布。
// 复用侧边栏已有的 documentPreview 通道（与内置图片预览同一路 workspace-files 读取），
// 不额外起本地服务、不改 Host，也不会写入/修改原文件。
window.__ModuleLoader__.load({
  id: '@local/excalidraw-preview',
  factory(require) {
    const React = require('react');
    const h = React.createElement;
    const BODY_ID = '@local/excalidraw-preview/body';

    const SANS = "Inter, -apple-system, 'PingFang SC', 'Helvetica Neue', system-ui, sans-serif";
    const HAND = "'Hannotate SC', 'Comic Sans MS', 'Virgil', cursive";
    const MONO = "ui-monospace, Menlo, 'Cascadia Code', monospace";

    const num = (v, d) => (typeof v === 'number' && isFinite(v) ? v : d === undefined ? 0 : d);
    const px = (n) => (Number.isFinite(n) ? Math.round(n * 100) / 100 : 0);

    // ---------------------------------------------------------------- 读取与解析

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
        } catch (error) {
          return '';
        }
      }
      return '';
    }

    function parseScene(content) {
      const raw = textOf(content);
      if (!raw) return null;
      try {
        const json = JSON.parse(raw);
        if (json && Array.isArray(json.elements)) return json;
        if (json && json.type === 'excalidraw' && json.elements) return json;
      } catch (error) {
        /* 不是合法 JSON */
      }
      return null;
    }

    // ---------------------------------------------------------------- 几何

    function elementBox(el) {
      const sw = num(el.strokeWidth, 1);
      if (el.type === 'line' || el.type === 'arrow' || el.type === 'freedraw') {
        const pts = Array.isArray(el.points) ? el.points : [];
        if (!pts.length) return null;
        let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
        for (const pt of pts) {
          const ax = num(el.x) + num(pt[0]);
          const ay = num(el.y) + num(pt[1]);
          if (ax < x0) x0 = ax;
          if (ay < y0) y0 = ay;
          if (ax > x1) x1 = ax;
          if (ay > y1) y1 = ay;
        }
        return { x: x0 - sw, y: y0 - sw, w: x1 - x0 + sw * 2, h: y1 - y0 + sw * 2 };
      }
      const w = num(el.width);
      const ht = num(el.height);
      let bw = w;
      let bh = ht;
      if (el.type === 'text' && (!w || !ht)) {
        const lines = String(el.text || '').split('\n');
        const fs = num(el.fontSize, 20);
        bw = w || Math.max(1, ...lines.map((l) => l.length)) * fs * 0.95;
        bh = ht || lines.length * fs * 1.25;
      }
      if (bw <= 0 && bh <= 0) return null;
      return { x: num(el.x) - sw, y: num(el.y) - sw, w: bw + sw * 2, h: bh + sw * 2 };
    }

    function sceneBounds(elements) {
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      for (const el of elements) {
        const b = elementBox(el);
        if (!b) continue;
        if (b.x < x0) x0 = b.x;
        if (b.y < y0) y0 = b.y;
        if (b.x + b.w > x1) x1 = b.x + b.w;
        if (b.y + b.h > y1) y1 = b.y + b.h;
      }
      if (!isFinite(x0)) return { x: 0, y: 0, w: 800, h: 600 };
      return { x: x0, y: y0, w: Math.max(1, x1 - x0), h: Math.max(1, y1 - y0) };
    }

    // ---------------------------------------------------------------- 元素

    function dashOf(el) {
      const sw = num(el.strokeWidth, 1);
      if (el.strokeStyle === 'dashed') return `${px(sw * 5)} ${px(sw * 4)}`;
      if (el.strokeStyle === 'dotted') return `${px(sw * 1.6)} ${px(sw * 2.8)}`;
      return undefined;
    }

    function fillOf(el) {
      const bg = el.backgroundColor;
      if (!bg || bg === 'transparent') return { fill: 'none', fillOpacity: undefined };
      if (el.fillStyle === 'solid') return { fill: bg, fillOpacity: undefined };
      return { fill: bg, fillOpacity: 0.22 };
    }

    function fontFor(el) {
      const fam = num(el.fontFamily, 1);
      if (fam === 2) return SANS;
      if (fam === 3) return MONO;
      if (fam === 4) return SANS;
      return HAND;
    }

    function renderText(el, key) {
      const fs = num(el.fontSize, 20);
      const color = el.strokeColor || '#1e1e1e';
      const lines = String(el.text == null ? '' : el.text).split('\n');
      const anchor = el.textAlign === 'center' ? 'middle' : el.textAlign === 'right' ? 'end' : 'start';
      const width = num(el.width);
      const bx = anchor === 'middle' ? num(el.x) + width / 2 : anchor === 'end' ? num(el.x) + width : num(el.x);
      const lh = 1.25;
      return h(
        'text',
        {
          key,
          x: px(bx),
          y: px(num(el.y) + fs * 0.92),
          fill: color,
          fontFamily: fontFor(el),
          fontSize: px(fs),
          fontWeight: 400,
          textAnchor: anchor,
          style: { whiteSpace: 'pre' },
          opacity: num(el.opacity, 1),
        },
        lines.map((line, i) =>
          h(
            'tspan',
            { key: i, x: px(bx), dy: i === 0 ? 0 : px(fs * lh) },
            line.length ? line : ' ',
          ),
        ),
      );
    }

    function renderElement(el, idx, files) {
      const key = String(el.id || idx);
      if (el.type === 'text') return renderText(el, key);

      const sw = px(num(el.strokeWidth, 1));
      const stroke = el.strokeColor || '#1e1e1e';
      const op = num(el.opacity, 1);
      const { fill, fillOpacity } = fillOf(el);
      const common = {
        stroke,
        strokeWidth: sw,
        fill,
        fillOpacity,
        strokeDasharray: dashOf(el),
        opacity: op,
        strokeLinecap: 'round',
        strokeLinejoin: 'round',
      };

      let node = null;
      const x = px(num(el.x));
      const y = px(num(el.y));
      const w = px(num(el.width));
      const ht = px(num(el.height));

      if (el.type === 'rectangle' || el.type === 'frame' || el.type === 'embeddable') {
        const r = el.roundness && el.roundness.type === 3 ? px(Math.min(w, ht) * 0.18) : undefined;
        node = h('rect', Object.assign({ key, x, y, width: w, height: ht, rx: r }, common,
          el.type === 'frame' ? { strokeDasharray: `${px(sw * 4)} ${px(sw * 3)}` } : null));
      } else if (el.type === 'diamond') {
        const pts = `${px(x + w / 2)},${y} ${x + w},${px(y + ht / 2)} ${px(x + w / 2)},${px(y + ht)} ${x},${px(y + ht / 2)}`;
        node = h('polygon', Object.assign({ key, points: pts }, common));
      } else if (el.type === 'ellipse') {
        node = h('ellipse', Object.assign({ key, cx: px(x + w / 2), cy: px(y + ht / 2), rx: px(w / 2), ry: px(ht / 2) }, common));
      } else if (el.type === 'line' || el.type === 'arrow' || el.type === 'freedraw') {
        const pts = Array.isArray(el.points) ? el.points : [];
        const d = pts.map((pt) => `${px(num(el.x) + num(pt[0]))},${px(num(el.y) + num(pt[1]))}`).join(' ');
        node = h('polyline', Object.assign({ key, points: d, fill: 'none' }, common));
        if (el.type === 'arrow' && pts.length >= 2) {
          // 箭头用自算三角形，保证跟线条同色（SVG marker 拿不到 stroke 颜色）
          const tipX = num(el.x) + num(pts[pts.length - 1][0]);
          const tipY = num(el.y) + num(pts[pts.length - 1][1]);
          const prevX = num(el.x) + num(pts[pts.length - 2][0]);
          const prevY = num(el.y) + num(pts[pts.length - 2][1]);
          const dx = tipX - prevX;
          const dy = tipY - prevY;
          const len = Math.hypot(dx, dy) || 1;
          const ux = dx / len;
          const uy = dy / len;
          const head = 9 + num(el.strokeWidth, 1) * 2.2;
          const half = head * 0.42;
          const baseX = tipX - ux * head;
          const baseY = tipY - uy * head;
          const headPts = [
            [px(tipX), px(tipY)],
            [px(baseX - uy * half), px(baseY + ux * half)],
            [px(baseX + uy * half), px(baseY - ux * half)],
          ].map((pt) => `${pt[0]},${pt[1]}`).join(' ');
          node = h('g', { key },
            node,
            h('polygon', { points: headPts, fill: stroke, stroke, strokeWidth: px(sw * 0.6), opacity: op, strokeLinejoin: 'round' }),
          );
        }
      } else if (el.type === 'image') {
        const file = el.fileId && files ? files[el.fileId] : null;
        if (file && file.dataURL) {
          node = h('image', { key, x, y, width: w, height: ht, href: file.dataURL, opacity: op, preserveAspectRatio: 'none' });
        } else {
          node = h('rect', Object.assign({ key, x, y, width: w, height: ht, stroke: '#bbb', fill: '#f2f2f2' }, { opacity: op }));
        }
      }

      if (!node) return null;
      const angle = num(el.angle, 0);
      if (angle !== 0) {
        const cx = px(x + w / 2);
        const cy = px(y + ht / 2);
        return h('g', { key, transform: `rotate(${px((angle * 180) / Math.PI)} ${cx} ${cy})` }, node);
      }
      return node;
    }

    // ---------------------------------------------------------------- 组件

    const STATUS_STYLE = { padding: 24, color: 'var(--dsw-alias-text-secondary, #888)', fontSize: 13, lineHeight: 1.7 };

    function CanvasBody(props) {
      const content = props.content;
      const scene = React.useMemo(() => parseScene(content), [content]);

      if (!content) return h('p', { style: STATUS_STYLE }, '加载中…');
      if (!scene) {
        return h(
          'div',
          { style: STATUS_STYLE },
          h('p', null, '无法解析该 .excalidraw 文件。'),
          h('p', null, '可能是损坏的文件，或不是 Excalidraw 场景 JSON。'),
        );
      }

      const elements = (scene.elements || []).filter((el) => el && !el.isDeleted);
      const bg = (scene.appState && scene.appState.viewBackgroundColor) || '#ffffff';
      if (!elements.length) {
        return h('p', { style: STATUS_STYLE }, h('span', null, '空白画布'), h('br'),
          h('span', null, '这个文件里还没有任何元素。'));
      }

      const box = sceneBounds(elements);
      const pad = Math.max(box.w, box.h) * 0.04;
      const viewBox = `${px(box.x - pad)} ${px(box.y - pad)} ${px(box.w + pad * 2)} ${px(box.h + pad * 2)}`;

      return h(
        'div',
        {
          style: {
            width: '100%',
            height: '100%',
            boxSizing: 'border-box',
            padding: 12,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            overflow: 'hidden',
            background: 'var(--dsw-alias-bg-secondary, #f4f4f5)',
          },
        },
        h(
          'svg',
          {
            viewBox,
            preserveAspectRatio: 'xMidYMid meet',
            style: {
              width: '100%',
              height: '100%',
              display: 'block',
              borderRadius: 8,
              background: bg,
              boxShadow: '0 1px 4px rgba(0,0,0,.14)',
            },
          },
          h('defs', null,
            h('marker', {
              id: 'exc-arrow',
              markerWidth: 10,
              markerHeight: 10,
              refX: 7,
              refY: 5,
              orient: 'auto',
              markerUnits: 'strokeWidth',
            }, h('path', { d: 'M0,0 L10,5 L0,10 z', fill: '#1e1e1e' })),
          ),
          h('g', null, elements.map((el, i) => renderElement(el, i, scene.files))),
        ),
      );
    }

    return {
      inject: ['documentPreviews', 'slots'],
      apply(ctx) {
        ctx.effect(() => ctx.documentPreviews.register({
          id: BODY_ID,
          extensions: ['excalidraw'],
          binaryExtensions: [],
          priority: 'extension',
          title: () => 'Excalidraw 画布',
          loading: 'bytes-complete',
          wrap: false,
        }), 'excalidraw-preview: definition');
        ctx.effect(() => ctx.slots.inject('sidebar.right.tab.document', () => ctx.slots.register(
          { name: 'sidebar.right.tab.document', key: BODY_ID },
          CanvasBody,
        )), 'excalidraw-preview: body');
      },
    };
  },
});
