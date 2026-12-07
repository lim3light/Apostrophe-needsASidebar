// Renders ```mermaid code blocks with the bundled mermaid.min.js (mermaid 12.4.1, MIT).
// The library is only fetched when the document actually contains a diagram.
// MERMAID_SRC is replaced with the library's file:// URI when this script is injected.
window.apostropheRenderMermaid = function () {
    // pandoc renders ```mermaid as <pre class="mermaid"><code>…</code></pre>
    const blocks = document.querySelectorAll("pre.mermaid");
    if (blocks.length === 0) {
        return Promise.resolve();
    }

    return new Promise((resolve) => {
        const script = document.createElement("script");
        script.src = MERMAID_SRC;
        script.onerror = () => resolve();
        script.onload = () => {
            // mermaid wants the bare diagram text, not the <code> wrapper
            blocks.forEach((pre) => { pre.textContent = pre.textContent; });

            // follow the preview theme: dark diagrams on a dark background
            const [r, g, b] = getComputedStyle(document.body).backgroundColor
                .match(/\d+/g).map(Number);
            const dark = (0.299 * r + 0.587 * g + 0.114 * b) < 128;

            mermaid.initialize({
                startOnLoad: false,
                securityLevel: "strict",
                theme: dark ? "dark" : "default",
            });
            // syntax errors render as mermaid's error diagram; don't block the preview
            mermaid.run({ nodes: blocks }).catch(() => {}).finally(resolve);
        };
        document.head.appendChild(script);
    });
};
