<script lang="ts">
  import { t } from '$lib/i18n';

  $: values = $t('ideal_role.values') as string[];

  const navLinks = [
    { key: 'nav.intro',        url: '/intro',        icon: 'fa-address-card' },
    { key: 'nav.experience',   url: '/experience',   icon: 'fa-briefcase' },
    { key: 'nav.skills',       url: '/skills',       icon: 'fa-code' },
    { key: 'nav.achievements', url: '/achievements', icon: '' },
  ];
</script>

<svelte:head>
  <title>{$t('ideal_role.page_title')}</title>
  <meta name="description" content="How Roberto Vallado works: fix problems once at the right level, measure before changing, secure by default, and roll out changes safely.">
</svelte:head>

<h1>{$t('ideal_role.h1')}</h1>

{#each ['ideal_role.p0','ideal_role.p1'] as key}
  <p>{$t(key)}</p>
{/each}

<h2>{$t('ideal_role.values_title')}</h2>
<p class="subtitle">{$t('ideal_role.values_sub')}</p>
<ul>
  {#each values as value}
    <li>{value}</li>
  {/each}
</ul>

<p class="more">
  {$t('ideal_role.more')} <a href="/intro">{$t('ideal_role.more_intro')}</a>
  {$t('ideal_role.more_mid')} <a href="/achievements">{$t('ideal_role.more_achievements')}</a>{$t('ideal_role.more_end')}
  <a href="/contact">{$t('ideal_role.more_contact')}</a>.
</p>

<div class="other-pages">
  {#each navLinks as { key, url, icon }}
    <a href={url} class="no-underline">
      <button class="big-btn">{#if icon}<i class="fa-solid {icon}"></i>{/if}{$t(key)}</button>
    </a>
  {/each}
</div>

<style lang="scss">
h2 { font-size: 1.2rem; font-weight: 600; margin: 2rem 0 0.5rem 0; }
.subtitle { margin: 0 0 0.5rem 0; font-size: 0.8rem; font-style: italic; opacity: 0.8; }
ul { margin: 0; padding-left: 1rem; font-size: 1rem; li { margin: 0.35rem 0; line-height: 1.5; } }
p { font-size: 1rem; margin: 0 0 0.5rem 0; }
.more { margin-top: 2rem; }
.other-pages {
  display: grid; align-items: center;
  grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 1rem; margin: 1rem 0;
  a button { margin: 0; font-size: 1rem; padding: 0.5rem; }
}
</style>
