<script lang="ts">
  // lualine-style status line + Neovim command line.
  // Hidden keys (not advertised): j/k scroll, gg/G top/bottom, Ctrl-d/Ctrl-u half page,
  // ":" opens the command line -> :e <page>, :w (download), :q (home), :set lang=fr|en,
  // :colorscheme nightfly|moonfly|tokyonight|carbonfox|cyberdream, :help.
  import { onMount, tick } from 'svelte';
  import { goto } from '$app/navigation';
  import { locale, setLocale, LOCALES, type Locale } from '$lib/i18n';
  import { INVENTORY } from '$lib/inventory';

  export let main: HTMLElement | null = null;
  export let fileName = 'resume.yml';

  const PAGES: Record<string, string> = {
    resume: '/', 'resume.yml': '/', index: '/', home: '/',
    intro: '/intro', experience: '/experience', achievements: '/achievements',
    skills: '/skills', 'how-i-work': '/how-i-work', contact: '/contact', download: '/download',
  };

  const DEFAULT_SCHEME = 'nightfly';
  const SCHEMES = ['nightfly', 'moonfly', 'tokyonight', 'carbonfox', 'cyberdream'];

  function currentScheme() {
    return document.documentElement.dataset.theme || DEFAULT_SCHEME;
  }
  function setScheme(name: string) {
    const root = document.documentElement;
    if (name === DEFAULT_SCHEME) delete root.dataset.theme;
    else root.dataset.theme = name;
    try { localStorage.setItem('colorscheme', name); } catch { /* private mode */ }
    const bg = getComputedStyle(root).getPropertyValue('--background').trim();
    document.querySelector('meta[name="theme-color"]')?.setAttribute('content', bg);
  }

  // ---- secret :inventory (deliberately left out of :help)
  type Status = 'checking' | 'up' | 'down';
  let inventoryOpen = false;
  let status: Record<string, Status> = {};

  async function probe(host: string) {
    // no-cors: the response is opaque, but a network error still rejects
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 6000);
    try {
      await fetch(`https://${host}/`, { mode: 'no-cors', cache: 'no-store', signal: ctrl.signal });
      status = { ...status, [host]: 'up' };
    } catch {
      status = { ...status, [host]: 'down' };
    } finally {
      clearTimeout(timer);
    }
  }
  function openInventory() {
    inventoryOpen = true;
    message = '';
    status = Object.fromEntries(INVENTORY.map((i) => [i.host, 'checking' as Status]));
    INVENTORY.forEach((i) => probe(i.host));
  }
  function closeInventory() { inventoryOpen = false; }
  function openItem(index: number) {
    const item = INVENTORY[index];
    if (item) window.open(`https://${item.host}`, '_blank', 'noopener');
  }

  let mode: 'NORMAL' | 'COMMAND' = 'NORMAL';
  let cmd = '';
  let message = '';
  let input: HTMLInputElement;
  let position = 'Top';
  let pendingG = false;

  // ---- scrolling: the editor scrolls on desktop, the window on mobile
  function scroller(): { el: HTMLElement | Window; top: number; max: number; height: number } {
    if (main && main.scrollHeight > main.clientHeight + 1 && getComputedStyle(main).overflowY !== 'visible') {
      return { el: main, top: main.scrollTop, max: main.scrollHeight - main.clientHeight, height: main.clientHeight };
    }
    const d = document.documentElement;
    return { el: window, top: window.scrollY, max: d.scrollHeight - window.innerHeight, height: window.innerHeight };
  }
  function scrollBy(dy: number) { scroller().el.scrollBy({ top: dy, behavior: 'smooth' }); }
  function scrollTo(y: number) { scroller().el.scrollTo({ top: y, behavior: 'smooth' }); }

  function updatePosition() {
    const s = scroller();
    if (s.max <= 1 || s.top <= 0) position = s.max <= 1 ? 'All' : 'Top';
    else if (s.top >= s.max - 1) position = 'Bot';
    else position = `${Math.round((s.top / s.max) * 100)}%`;
  }

  // ---- commands
  function run(raw: string) {
    const [name, ...args] = raw.trim().toLowerCase().split(/\s+/);
    const arg = args.join(' ').replace(/\.md$/, '');
    switch (name) {
      case 'e': case 'edit': case 'o': case 'open': {
        const url = PAGES[arg];
        if (url) { goto(url); message = `"${arg.includes('.') ? arg : arg + '.md'}"`; }
        else message = `E32: No file name. Try :e intro|experience|achievements|skills|how-i-work|contact`;
        break;
      }
      case 'w': case 'write': case 'wq': case 'x':
        goto('/download'); message = '"cv.pdf" written';
        break;
      case 'q': case 'quit': case 'q!':
        goto('/'); message = '';
        break;
      case 'set': case 'lang': {
        const value = (args[0] || '').replace(/^lang=/, '') as Locale;
        if ((LOCALES as readonly string[]).includes(value)) { setLocale(value); message = `lang=${value}`; }
        else message = `E518: Unknown option: ${args[0] || ''}`;
        break;
      }
      case 'colo': case 'colorscheme':
        if (!arg) message = currentScheme();
        else if (SCHEMES.includes(arg)) { setScheme(arg); message = ''; }
        else message = `E185: Cannot find color scheme '${arg}'`;
        break;
      case 'inv': case 'inventory':
        openInventory();
        break;
      case 'h': case 'help':
        message = [
          ':e <file>      open a page: intro, experience, achievements, skills, how-i-work, contact',
          ':w             download the PDF',
          ':set lang=fr   or lang=en',
          ':q             back home',
          `:colo <name>   ${SCHEMES.join(', ')}`,
          'j/k  gg/G      scroll, top, bottom',
        ].join('\n');
        break;
      case '': message = ''; break;
      default:
        message = `E492: Not an editor command: ${raw.trim()}`;
    }
  }

  async function openCmdline() {
    inventoryOpen = false;
    mode = 'COMMAND'; cmd = ''; message = '';
    await tick(); input?.focus();
  }
  function closeCmdline() { mode = 'NORMAL'; cmd = ''; input?.blur(); }

  function onCmdKey(e: KeyboardEvent) {
    if (e.key === 'Enter') { e.preventDefault(); const c = cmd; closeCmdline(); run(c); }
    else if (e.key === 'Escape') { e.preventDefault(); closeCmdline(); }
    else if (e.key === 'Backspace' && cmd === '') { e.preventDefault(); closeCmdline(); }
  }

  function typing(target: EventTarget | null) {
    const t = target as HTMLElement | null;
    return !!t && (t.isContentEditable || ['INPUT', 'TEXTAREA', 'SELECT'].includes(t.tagName));
  }

  function onKey(e: KeyboardEvent) {
    if (mode === 'COMMAND' || typing(e.target) || e.altKey || e.metaKey) return;
    if (inventoryOpen && !e.ctrlKey) {
      // like Neovim's "Press ENTER or type command to continue"
      if (/^[1-9]$/.test(e.key)) { e.preventDefault(); openItem(Number(e.key) - 1); return; }
      if (e.key === ':') { e.preventDefault(); openCmdline(); return; }
      if (['Enter', 'Escape', 'q', ' '].includes(e.key)) { e.preventDefault(); closeInventory(); return; }
    }
    if (e.ctrlKey) {
      const half = scroller().height / 2;
      if (e.key === 'd') { e.preventDefault(); scrollBy(half); }
      else if (e.key === 'u') { e.preventDefault(); scrollBy(-half); }
      return;
    }
    const key = e.key;
    if (key !== 'g') pendingG = false;
    switch (key) {
      case 'j': scrollBy(66); break;
      case 'k': scrollBy(-66); break;
      case 'G': scrollTo(scroller().max); break;
      case 'g':
        if (pendingG) { scrollTo(0); pendingG = false; } else pendingG = true;
        break;
      case ':': e.preventDefault(); openCmdline(); return;
      case 'Escape': message = ''; return;
      default: return;
    }
    message = '';
  }

  // `main` is bound by the parent and may arrive after this component mounts
  let attached: HTMLElement | null = null;
  $: if (main !== attached) {
    attached?.removeEventListener('scroll', updatePosition);
    main?.addEventListener('scroll', updatePosition, { passive: true });
    attached = main;
  }

  onMount(() => {
    const opts = { passive: true } as const;
    window.addEventListener('scroll', updatePosition, opts);
    window.addEventListener('resize', updatePosition, opts);
    updatePosition();
    return () => {
      attached?.removeEventListener('scroll', updatePosition);
      window.removeEventListener('scroll', updatePosition);
      window.removeEventListener('resize', updatePosition);
    };
  });

  $: if (typeof window !== 'undefined') fileName, setTimeout(updatePosition, 300);
</script>

<svelte:window on:keydown={onKey} />

<footer class="statusline" class:command={mode === 'COMMAND'} aria-hidden="true">
  <span class="sec mode">{mode}</span>
  <span class="sec branch"><i class="fa-solid fa-code-branch"></i> main</span>
  <span class="sec file">{fileName}</span>
  <span class="fill"></span>
  <span class="sec info hide-sm">{$locale} · utf-8 · unix</span>
  <span class="sec pos">{position}</span>
  <span class="sec mode right">{$locale.toUpperCase()}</span>
</footer>

{#if inventoryOpen}
  <div class="pager" role="dialog" aria-label="Inventory">
    <div class="pager-title">:inventory</div>
    <ol class="inventory">
      {#each INVENTORY as item, i}
        <li>
          <span class="idx">{i + 1}</span>
          <span class="dot {status[item.host]}" title={status[item.host]}>
            {status[item.host] === 'up' ? '●' : status[item.host] === 'down' ? '○' : '◌'}
          </span>
          <a href={`https://${item.host}`} target="_blank" rel="noopener noreferrer">{item.host}</a>
          <span class="label">{item.label}{item.onHub ? '' : ' [hidden]'}</span>
        </li>
      {/each}
    </ol>
    <button class="press-enter" on:click={closeInventory}>Press ENTER or type command to continue</button>
  </div>
{/if}

<div class="cmdline" class:active={mode === 'COMMAND' || message}>
  {#if mode === 'COMMAND'}
    <span class="colon">:</span><input
      bind:this={input}
      bind:value={cmd}
      on:keydown={onCmdKey}
      on:blur={() => mode === 'COMMAND' && closeCmdline()}
      aria-label="Command"
      autocomplete="off"
      spellcheck="false"
    />
  {:else}
    <span class="msg" class:error={message.startsWith('E')}>{message}</span>
  {/if}
</div>

<style lang="scss">
  .statusline {
    flex-shrink: 0;
    height: var(--statusbar-height);
    display: flex;
    align-items: stretch;
    background: var(--statusline-bg);
    color: var(--text-color);
    font-size: 0.75rem;
    white-space: nowrap;
    overflow: hidden;
  }
  .sec {
    position: relative;
    display: flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0 0.9rem 0 0.75rem;
  }
  // powerline-style arrows between left sections
  .mode, .branch {
    &::after {
      content: '';
      position: absolute;
      right: -8px;
      top: 0;
      z-index: 1;
      border-top: calc(var(--statusbar-height) / 2) solid transparent;
      border-bottom: calc(var(--statusbar-height) / 2) solid transparent;
      border-left: 8px solid var(--arrow);
    }
  }
  .mode {
    --arrow: var(--statusbar);
    background: var(--statusbar);
    color: var(--background-sidebar);
    font-weight: 700;
    letter-spacing: 0.06em;
  }
  .command .mode { --arrow: var(--accent-number); background: var(--accent-number); }
  .branch {
    --arrow: var(--statusline-mid);
    background: var(--statusline-mid);
    color: var(--primary);
    padding-left: 1.1rem;
  }
  .file { padding-left: 1.1rem; color: var(--text-color-bright); }
  .fill { flex: 1; }
  .info { color: var(--text-color-dim); }
  .pos { background: var(--statusline-mid); color: var(--primary); }
  .mode.right::after { display: none; }

  .cmdline {
    flex-shrink: 0;
    min-height: var(--cmdline-height); // grows for long messages like :help
    display: flex;
    align-items: center;
    padding: 0 0.6rem;
    background: var(--background);
    font-size: 0.8rem;
    color: var(--text-color-bright);
    .colon { color: var(--text-color-bright); }
    input {
      flex: 1;
      background: transparent;
      border: none;
      outline: none;
      color: var(--text-color-bright);
      font-family: var(--font-family);
      font-size: 0.8rem;
      padding: 0;
      caret-color: var(--text-color-bright);
    }
    .msg { padding: 0.15rem 0; line-height: 1.4; white-space: pre-wrap; }
    .msg.error { color: #ff5454; }
  }

  // :inventory message pane, above the status line like Neovim's
  .pager {
    position: fixed;
    left: var(--sidebar-width);
    right: 0;
    bottom: calc(var(--statusbar-height) + var(--cmdline-height));
    z-index: 30;
    max-height: 60vh;
    overflow-y: auto;
    padding: 0.5rem 0.75rem 0.4rem;
    background: var(--background-sidebar);
    border-top: 1px solid var(--border-color);
    font-size: 0.8rem;
    color: var(--text-color);
    .pager-title { color: var(--text-color-dim); margin-bottom: 0.35rem; }
    .inventory {
      list-style: none;
      margin: 0;
      padding: 0;
      li {
        display: grid;
        grid-template-columns: 1.5rem 1.25rem minmax(16rem, max-content) 1fr;
        align-items: baseline;
        gap: 0.5rem;
        padding: 0.12rem 0;
      }
    }
    .idx { color: var(--accent-number); text-align: right; }
    .dot { text-align: center; }
    .dot.up { color: var(--accent-string); }
    .dot.down { color: #ff5454; }
    .dot.checking { color: var(--text-color-dim); }
    a { color: var(--primary); }
    .label { color: var(--text-color-dim); }
    .press-enter {
      margin-top: 0.4rem;
      padding: 0;
      background: none;
      border: none;
      font-family: var(--font-family);
      font-size: 0.8rem;
      color: var(--accent-string);
      cursor: pointer;
    }
  }

  @media (max-width: 768px) {
    .hide-sm { display: none; }
    .pager {
      left: 0;
      bottom: 0;
      max-height: 70vh;
      .inventory li { grid-template-columns: 1.25rem 1rem 1fr; }
      .label { grid-column: 3; font-size: 0.75rem; }
    }
    .cmdline:not(.active) { display: none; }
    .cmdline.active { position: sticky; bottom: 0; }
  }
</style>
