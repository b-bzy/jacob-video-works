// Video preview: register mp4/mov/m4v/webm with the sidebar document previewer.
// The file bytes arrive through the same workspace-files read channel that the
// built-in image previewer uses, so no extra host route or local server is needed.
window.__ModuleLoader__.load({
  id: '@local/video-preview',
  factory(require) {
    const React = require('react');
    const h = React.createElement;
    const VIDEO_ID = '@local/video-preview/body';
    const EXT_MIME = {
      mp4: 'video/mp4',
      m4v: 'video/mp4',
      mov: 'video/quicktime',
      webm: 'video/webm',
    };

    function mimeOf(address) {
      const name = String(address).split(/[\\/]/).pop().split('?')[0].toLowerCase();
      const dot = name.lastIndexOf('.');
      const ext = dot >= 0 ? name.slice(dot + 1) : '';
      return EXT_MIME[ext] || 'video/mp4';
    }

    function VideoBody(props) {
      const content = props.content;
      const data = content && content.kind === 'bytes' ? content.data : undefined;
      const [url, setUrl] = React.useState(null);
      const [failed, setFailed] = React.useState(false);

      React.useEffect(function () {
        if (!data) return undefined;
        let objectUrl;
        try {
          objectUrl = URL.createObjectURL(new Blob([data], { type: mimeOf(props.resourceAddress) }));
          setUrl(objectUrl);
          setFailed(false);
        } catch (error) {
          setFailed(true);
        }
        return function () {
          if (objectUrl) URL.revokeObjectURL(objectUrl);
        };
      }, [data, props.resourceAddress]);

      const statusStyle = { padding: 24, color: 'var(--dsw-alias-text-secondary, #888)', fontSize: 13 };
      if (!data) return h('p', { style: statusStyle }, content ? '无法读取该文件' : '加载中…');
      if (failed) return h('p', { style: statusStyle }, '该视频无法解码');
      if (!url) return h('p', { style: statusStyle }, '加载中…');

      return h('div', {
        style: {
          width: '100%',
          height: '100%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          padding: 16,
          boxSizing: 'border-box',
        },
      }, h('video', {
        src: url,
        controls: true,
        playsInline: true,
        preload: 'metadata',
        style: {
          maxWidth: '100%',
          maxHeight: '100%',
          borderRadius: 8,
          background: '#000',
        },
      }));
    }

    return {
      inject: ['documentPreviews', 'slots'],
      apply(ctx) {
        ctx.effect(() => ctx.documentPreviews.register({
          id: VIDEO_ID,
          extensions: ['mp4', 'm4v', 'mov', 'webm'],
          binaryExtensions: ['mp4', 'm4v', 'mov', 'webm'],
          priority: 'extension',
          title: () => '视频',
          loading: 'bytes-complete',
          wrap: false,
        }), 'video-preview: definition');
        ctx.effect(() => ctx.slots.inject('sidebar.right.tab.document', () => ctx.slots.register(
          { name: 'sidebar.right.tab.document', key: VIDEO_ID },
          VideoBody,
        )), 'video-preview: body');
      },
    };
  },
});
