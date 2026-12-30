import Image from 'next/image';
import Link from 'next/link';

export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen flex">
      {/* Left panel — brand */}
      <div className="hidden lg:flex lg:w-1/2 bg-gradient-hero flex-col items-center justify-center p-12 relative overflow-hidden">
        {/* Decorative blobs */}
        <div className="absolute top-20 left-10 w-64 h-64 bg-primary/30 rounded-full blur-3xl" />
        <div className="absolute bottom-20 right-10 w-96 h-96 bg-accent/20 rounded-full blur-3xl" />

        <div className="relative z-10 text-center">
          <Image src="/logo.png" alt="SIA" width={120} height={120} className="mx-auto mb-8" />
          <h1 className="font-heading text-4xl font-bold text-white mb-4 leading-tight">
            Story Intelligence<br />Academy
          </h1>
          <p className="text-xl text-gray-300 mb-12">
            Transform your knowledge into stories.
          </p>

          {/* Pipeline preview */}
          <div className="space-y-4 text-left max-w-sm">
            {[
              { n: '1', label: 'Importez votre cours', sub: 'PDF ou texte' },
              { n: '2', label: 'Génération de l\'histoire', sub: 'Personnalisée selon votre niveau' },
              { n: '3', label: 'Bande dessinée', sub: '8 scènes illustrées' },
              { n: '4', label: 'Quiz automatique', sub: 'Testez vos connaissances' },
            ].map((item) => (
              <div key={item.n} className="flex items-center gap-4 glass rounded-xl p-3">
                <div className="w-8 h-8 rounded-full bg-gradient-sia flex items-center justify-center text-white text-sm font-bold flex-shrink-0">
                  {item.n}
                </div>
                <div>
                  <p className="text-white text-sm font-medium">{item.label}</p>
                  <p className="text-gray-400 text-xs">{item.sub}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Right panel — form */}
      <div className="flex-1 flex flex-col items-center justify-center p-6 bg-surface">
        <div className="w-full max-w-md">
          {/* Mobile logo */}
          <div className="lg:hidden flex items-center justify-center gap-2 mb-8">
            <Image src="/logo.png" alt="SIA" width={40} height={40} />
            <span className="font-heading font-bold text-xl bg-gradient-sia bg-clip-text text-transparent">
              SIA
            </span>
          </div>

          {children}

          <p className="mt-8 text-center text-xs text-text-light">
            <Link href="/" className="hover:text-primary transition">
              Retour à l'accueil
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
