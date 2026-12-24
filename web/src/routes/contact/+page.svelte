<script lang="ts">
  import { t } from '$lib/i18n';
  // assembled only on click, so the address never appears as plain text in the page or its code
  const parts = ['contact', 'robertovallado', 'dev'];
  let email = '';
  const revealEmail = () => {
    email = `${parts[0]}@${parts[1]}.${parts[2]}`;
    navigator.clipboard?.writeText(email).catch(() => {});
  };
</script>

<svelte:head>
  <title>{$t('contact.page_title')}</title>
  <meta name="description" content="Contact Roberto Vallado, full-stack .NET developer focused on application security. Email, LinkedIn and GitHub.">
</svelte:head>

<h1>{$t('contact.h1')}</h1>

<p>{$t('contact.intro')}</p>
<p>
  {$t('contact.email_label')}
  {#if email}
    <a href={`mailto:${email}`}>{email}</a>
  {:else}
    <button on:click={revealEmail} class="small-btn no-float" title={$t('contact.reveal')}>
      {$t('contact.reveal')}
    </button>
  {/if}
</p>
<p>{$t('contact.thanks')}</p>

<div class="some-text">
  <p>
    {$t('contact.learn_more')} <a href="/intro">{$t('contact.intro_page')}</a>
    {$t('contact.browse')}
    <a href="/skills">{$t('contact.skills_page')}</a>,
    <a href="/experience">{$t('contact.experience_page')}</a> {$t('achievements.and') || 'and'}
    <a href="/achievements">{$t('contact.achievements_page')}</a>
    {$t('contact.fit')}
  </p>
  <p>
    {$t('contact.pdf')} <a href="/download">{$t('contact.here')}</a>.
  </p>
  <p>
    {$t('contact.also_on')}
    <a href="https://www.linkedin.com/in/roberto-vallado/" target="_blank">LinkedIn</a>
    {$t('contact.and')}
    <a href="https://github.com/RobertoVallado" target="_blank">GitHub</a>.
  </p>
  <p>
    {$t('contact.ideal_role')} <a href="/how-i-work">{$t('contact.ideal_role_page')}</a>{$t('contact.ideal_role_end')}
  </p>
</div>

<style lang="scss">
.some-text {
  font-size: 0.8rem;
  border: 2px solid var(--primary);
  padding: 0.25rem 0.5rem;
  margin: 2rem auto 1rem auto;
  border-radius: 4px;
  background: var(--primary-transparent);
  b, a { font-weight: 500; }
}
</style>
