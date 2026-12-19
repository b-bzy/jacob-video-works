import React, { useEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { Excalidraw } from '@excalidraw/excalidraw';
import cssText from '@excalidraw/excalidraw/index.css';

let styleInjected = false;

function injectStyle() {
  if (styleInjected || document.getElementById('exc-editor-style')) return;
  const el = document.createElement('style');
  el.id = 'exc-editor-style';
  el.textContent = cssText;
  document.head.appendChild(el);
  styleInjected = true;
}

/** 只保留能 JSON 序列化的 appState 字段，避免 Map/函数写进文件。 */
function serializableState(state) {
  const out = {};
  for (const key of Object.keys(state || {})) {
    const value = state[key];
    const type = typeof value;
    if (value === null || type === 'string' || type === 'number' || type === 'boolean') out[key] = value;
  }
  return out;
}

const barStyle = {
  flex: '0 0 auto',
  display: 'flex',
  alignItems: 'center',
  justifyContent: 'flex-end',
  gap: 8,
  padding: '4px 8px',
  fontSize: 12,
  background: 'var(--dsw-alias-bg-elevated, #fff)',
  borderBottom: '1px solid var(--dsw-alias-border-secondary, rgba(0,0,0,.10))',
};

const btnStyle = {
  all: 'unset',
  cursor: 'pointer',
  padding: '4px 10px',
  borderRadius: 6,
  fontSize: 12,
  lineHeight: '18px',
  background: 'var(--dsw-alias-bg-secondary, #f1f1f2)',
  color: 'var(--dsw-alias-text-primary, #111)',
};

function Shell({ scene, address }) {
  const [status, setStatus] = useState('');
  const [dirty, setDirty] = useState(false);
  const [tone, setTone] = useState('muted');
  const apiRef = useRef(null);
  const initialRef = useRef(null);
  const firstChangeRef = useRef(true);

  if (!initialRef.current) {
    initialRef.current = {
      elements: (scene && scene.elements) || [],
      appState: {
        ...(scene && scene.appState ? serializableState(scene.appState) : {}),
        collaborators: new Map(),
      },
      files: (scene && scene.files) || {},
      scrollToContent: true,
    };
  }

  useEffect(() => {
    if (!dirty) return undefined;
    const timer = setTimeout(() => setStatus(dirty ? '有未保存的改动' : ''), 0);
    return () => clearTimeout(timer);
  }, [dirty]);

  async function save() {
    const api = apiRef.current;
    if (!api) return;
    setStatus('保存中…');
    setTone('muted');
    try {
      const next = {
        type: 'excalidraw',
        version: 2,
        source: (scene && scene.source) || 'https://excalidraw.com',
        elements: api.getSceneElements(),
        appState: serializableState(api.getAppState()),
        files: api.getFiles(),
      };
      const res = await fetch('/plugin/excalidraw/save', {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ address, scene: next }),
      });
      const json = await res.json().catch(() => ({ ok: false, error: '响应不是 JSON' }));
      if (!res.ok || !json.ok) throw new Error(json.error || `HTTP ${res.status}`);
      setDirty(false);
      setTone('ok');
      setStatus('已保存 ' + (json.bytes ? Math.round(json.bytes / 1024) + 'KB' : ''));
    } catch (error) {
      setTone('err');
      setStatus('保存失败：' + (error && error.message ? error.message : String(error)));
    }
  }

  function reload() {
    if (!window.confirm('放弃当前改动，重新载入文件？')) return;
    setDirty(false);
    setStatus('请重新打开文件以载入');
  }

  return React.createElement('div', { style: { display: 'flex', flexDirection: 'column', width: '100%', height: '100%' } },
    React.createElement('div', { style: barStyle },
      React.createElement('span', {
        style: {
          maxWidth: 260,
          overflow: 'hidden',
          textOverflow: 'ellipsis',
          whiteSpace: 'nowrap',
          color: tone === 'err' ? 'var(--dsw-alias-state-error-primary, #c33)'
            : tone === 'ok' ? 'var(--dsw-alias-state-success-primary, #16794a)'
              : 'var(--dsw-alias-text-secondary, #777)',
        },
      }, status || (dirty ? '已修改，未保存' : '已同步')),
      React.createElement('button', { style: btnStyle, onClick: reload }, '重新载入'),
      React.createElement('button', {
        style: { ...btnStyle, background: dirty ? 'var(--dsw-alias-state-business-primary, #4176e6)' : undefined, color: dirty ? '#fff' : undefined },
        onClick: save,
      }, '保存到文件'),
    ),
    React.createElement('div', { style: { flex: 1, minHeight: 0, position: 'relative' } },
      React.createElement(Excalidraw, {
        initialData: initialRef.current,
        excalidrawAPI: (api) => { apiRef.current = api; },
        onChange: () => {
          if (firstChangeRef.current) { firstChangeRef.current = false; return; }
          setDirty(true);
        },
        UIOptions: { canvasActions: { loadScene: false, saveAsImage: true } },
        theme: 'light',
      }),
    ),
  );
}

export function mount(container, options) {
  injectStyle();
  const root = createRoot(container);
  root.render(React.createElement(Shell, options));
  return () => {
    try { root.unmount(); } catch (error) { /* 已卸载 */ }
  };
}
