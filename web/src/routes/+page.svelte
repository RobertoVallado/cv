<script lang="ts">
	import '../styles/resume-main.scss';
	import { locale, t } from '$lib/i18n';

	export let data: any;

	const makeUrlretty = (url: string) => url.replace(/(^\w+:|^)\/\//, '');

	const MONTHS = {
		en: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
		fr: ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.'],
	};
	$: formatData = (date: string) => {
		if (!date || date === 'Present') return $t('experience.present');
		if (!date.match(/^\d{4}-\d{2}$/)) return date;
		const [year, month] = date.split('-');
		return `${MONTHS[isFr ? 'fr' : 'en'][parseInt(month) - 1]} ${year}`;
	}
	// French variant of a field (`field-fr`) when the locale is French and it is set
	$: loc = (obj: any, field: string) => (isFr && obj[`${field}-fr`]) || obj[field];

	$: isFr = $locale === 'fr';
	$: personalStatement = isFr && data['personal-statement-fr']
		? data['personal-statement-fr']
		: data['personal-statement'];
</script>

<svelte:head>
	<title>Roberto Vallado | CV</title>
	<meta name="description" content="CV of Roberto Vallado. Full-stack .NET developer focused on application security, based in Québec, Canada. C#, ASP.NET Core, Blazor, Angular, SQL Server, Azure DevOps.">
</svelte:head>

<div class="resume">
  <!-- Resume head -->
	<section class="basics">
    <h1>{data.basics.name}</h1>
		<div class="contacts">
			<p>{data.basics.email}</p>
			<p><a href={data.basics.url}>{makeUrlretty(data.basics.url)}</a></p>
			<p>{data.basics.location.address}</p>
		</div>
  </section>

	<!-- Personal statement -->
  <section class="personal-statement">
    <p>{personalStatement}</p>
		<a href="/intro">
			<button class="small-btn">
				<i class="nav-icon fa-solid fa-address-card"></i>
				{$t('home.view_bio')}
				<i class="fa-solid fa-arrow-right"></i>
			</button>
		</a>
  </section>

	{#if data.work && data.work.length > 0}
		<section class="work">
			<h2>{$t('nav.experience')}</h2>
			{#each data.work as job}
				<div>
					<h3>{loc(job, 'name')}</h3>
					<h4>
						{isFr && job['position-fr'] ? job['position-fr'] : job.position}
						<span class="grey">{formatData(job.startDate)} - {formatData(job.endDate)}</span>
					</h4>
					<ul>
						{#each (isFr && job['highlights-fr'] ? job['highlights-fr'] : job.highlights) as highlight}
							<li>{highlight}</li>
						{/each}
					</ul>
				</div>
			{/each}
			<a href="/experience">
				<button class="small-btn">
					<i class="nav-icon fa-solid fa-briefcase"></i>
					{$t('home.view_experience')}
					<i class="fa-solid fa-arrow-right"></i>
				</button>
			</a>
		</section>
	{/if}

	{#if data.education && data.education.length > 0}
	<section class="education">
		<h2>{$t('home.education')}</h2>
    {#each data.education as edu}
      <div>
        <h3>{edu.institution}</h3>
        <h4>{loc(edu, 'area') ? `${loc(edu, 'area')} (${loc(edu, 'studyType')})` : loc(edu, 'studyType')}</h4>
        {#if loc(edu, 'score')}<p>{loc(edu, 'score')}</p>{/if}
      </div>
    {/each}
  </section>
	{/if}

  <section class="skills">
    <h2>{$t('nav.skills')}</h2>
		<ul>
		{#each data.skills as skill}
			<li>
				<b>{loc(skill, 'name')}: </b> {loc(skill, 'keywords').join(', ')}
			</li>
    {/each}
		</ul>
		<a href="/skills">
			<button class="small-btn">
				<i class="nav-icon fa-solid fa-code"></i>
				{$t('home.view_skills')}
				<i class="fa-solid fa-arrow-right"></i>
			</button>
		</a>
  </section>

  <section class="achievements">
		<h2>{$t('nav.achievements')}</h2>
		<ul>
			{#each (data.achievements || []) as achievement}
				<li>
					{isFr && achievement['text-fr'] ? achievement['text-fr'] : achievement.text}
					{#if achievement.source}
						<a href={achievement.source} title={makeUrlretty(achievement.source)} target="_blank" rel="nofollow">
							<i class="achievement-link fa-solid fa-link"></i>
						</a>
					{/if}
				</li>
			{/each}
		</ul>
		<a href="/achievements">
			<button class="small-btn">
				<i class="nav-icon fa-solid fa-star"></i>
				{$t('home.view_achievements')}
				<i class="fa-solid fa-arrow-right"></i>
			</button>
		</a>
	</section>

	{#if data.awards?.length}
	<section class="achievements">
		<h2>{$t('achievements.awards')}</h2>
		<ul>
			{#each (data.awards || []) as award}
				<li>
					<b>{award.title}</b> - <i>{isFr && award['summary-fr'] ? award['summary-fr'] : award.summary}</i>
					{#if award.source}
						<a href={award.source} title={makeUrlretty(award.source)} target="_blank" rel="nofollow">
							<i class="achievement-link fa-solid fa-link"></i>
						</a>
					{/if}
				</li>
			{/each}
		</ul>
  </section>
	{/if}
</div>
<style>
.achievement-link {
	color: var(--text-color);
	opacity: 0.8;
	font-size: 0.6rem;
	transition: all 0.2s ease-in-out;
	&:hover {
		color: var(--primary);
	}
}
</style>
