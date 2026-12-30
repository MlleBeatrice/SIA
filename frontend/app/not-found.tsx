import Link from 'next/link';
import Image from 'next/image';
import { Button } from '@/components/ui/button';

export default function NotFound() {
  return (
    <div className="min-h-screen bg-surface flex flex-col items-center justify-center p-6 text-center">
      <Image src="/logo.png" alt="SIA" width={64} height={64} className="mb-6 opacity-50" />
      <h1 className="font-heading text-6xl font-bold text-navy mb-4">404</h1>
      <p className="text-xl text-text-light mb-8">Cette page n'existe pas.</p>
      <Link href="/dashboard">
        <Button>Retour au tableau de bord</Button>
      </Link>
    </div>
  );
}
