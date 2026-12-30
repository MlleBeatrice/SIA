import { redirect } from 'next/navigation';

// Redirect /dashboard → /(dashboard)/dashboard
export default function DashboardRedirect() {
  redirect('/dashboard');
}
