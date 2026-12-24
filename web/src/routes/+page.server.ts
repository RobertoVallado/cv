import yaml from 'js-yaml';
import { readFileSync } from 'fs';
import { resolve } from 'path';
export const prerender = true;
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = () => {
  const yamlText = readFileSync(resolve(process.cwd(), '..', 'resume.yml'), 'utf-8');
  const data = yaml.load(yamlText) as Record<string, any>;
  // the email is only revealed on the contact page, so it stays out of page data
  if (data.basics) delete data.basics.email;
  return data;
};
