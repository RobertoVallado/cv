<script lang="ts">
  // Neovim-style line-number gutter for the page it sits in.
  // Numbers one row per block of content (heading, paragraph, list item...),
  // then fills the rest of the window with "~" like an empty buffer.
  // Purely decorative: hidden from assistive technology.
  import { onMount, tick } from 'svelte';
  import { browser } from '$app/environment';
  import { afterNavigate } from '$app/navigation';
  import { locale } from '$lib/i18n';

  const SELECTOR = 'h1, h2, h3, h4, p, li, .job-header, .big-btn, .tech-list';
  const LINE = 22; // px between "~" rows
  const NR_HEIGHT = 20; // rendered height of one gutter number (0.78rem x 1.6)

  let el: HTMLDivElement;
  let rows: { top: number; n: number }[] = [];
  let tildes: number[] = [];
  let frame = 0;

  async function measure() {
    await tick();
    const page = el?.parentElement;
    if (!page) return;
    const base = page.getBoundingClientRect().top;
    const tops: number[] = [];
    page.querySelectorAll<HTMLElement>(SELECTOR).forEach((node) => {
      if (node.closest('.tech-list') && node.tagName === 'LI') return; // badges: one row per list
      const r = node.getBoundingClientRect();
      if (!r.height || !r.width) return;
      // centre the number on the element's first line of text
      const cs = getComputedStyle(node);
      const lh = parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.2;
      const firstLine = Math.min(lh, r.height);
      const top = Math.round(r.top - base + (parseFloat(cs.paddingTop) || 0) + (firstLine - NR_HEIGHT) / 2);
      if (!tops.some((t) => Math.abs(t - top) < 8)) tops.push(top);
    });
    tops.sort((a, b) => a - b);
    rows = tops.map((top, i) => ({ top, n: i + 1 }));

    // "~" from the end of the content to the bottom of the visible editor
    const end = page.offsetHeight;
    const main = page.closest('main');
    const visible = main && main.scrollHeight > 0 && getComputedStyle(main).overflowY !== 'visible'
      ? main.clientHeight
      : window.innerHeight;
    const count = Math.min(40, Math.max(3, Math.floor((visible - end) / LINE)));
    tildes = Array.from({ length: count }, (_, i) => end + 8 + i * LINE);
  }

  function schedule() {
    if (!browser) return;
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(() => measure());
  }

  afterNavigate(schedule);
  $: $locale, schedule();

  onMount(() => {
    const page = el.parentElement!;
    const ro = new ResizeObserver(schedule);
    ro.observe(page);
    window.addEventListener('resize', schedule);
    document.fonts?.ready.then(schedule);
    schedule();
    return () => {
      ro.disconnect();
      window.removeEventListener('resize', schedule);
      cancelAnimationFrame(frame);
    };
  });
</script>

<div class="gutter" bind:this={el} aria-hidden="true">
  {#each rows as { top, n } (n)}
    <span class="nr" class:first={n === 1} style="top: {top}px">{n}</span>
  {/each}
  {#each tildes as top}
    <span class="tilde" style="top: {top}px">~</span>
  {/each}
</div>

<style lang="scss">
  .gutter {
    position: absolute;
    top: 0;
    left: 0;
    width: var(--gutter-width);
    height: 100%;
    pointer-events: none;
    user-select: none;
    font-size: 0.78rem;
    line-height: 1.6;
  }
  .nr, .tilde {
    position: absolute;
    right: 1rem;
    color: var(--line-nr);
  }
  .nr.first { color: var(--accent-number); } /* CursorLineNr */
  .tilde {
    left: calc(var(--gutter-width) - 0.25rem);
    right: auto;
    color: var(--primary-darker);
  }
</style>
