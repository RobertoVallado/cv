// Old URL kept for existing links: /ideal-role -> /how-i-work
import { redirect } from '@sveltejs/kit';
export const prerender = true;
export const load = () => {
  redirect(308, '/how-i-work');
};
