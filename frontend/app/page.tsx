'use client';

import Link from 'next/link';
import Image from 'next/image';
import { BookOpen, Sparkles, GraduationCap, Zap, ArrowRight } from 'lucide-react';
import { motion } from 'framer-motion';

/**
 * SIA Landing Page
 * 
 * Identité anti-générique : pas de fond crème/beige, pas de robot, pas d'accent vermillon.
 * Hero qui démontre la transformation cours → BD visuellement.
 */

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-white">
      {/* Header */}
      <header className="fixed top-0 w-full z-50 bg-white/80 backdrop-blur-md border-b border-gray-100">
        <div className="container mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Image src="/logo.png" alt="SIA Logo" width={40} height={40} />
            <span className="font-heading font-bold text-xl bg-gradient-sia bg-clip-text text-transparent">
              SIA
            </span>
          </div>
          <nav className="hidden md:flex items-center gap-8">
            <Link href="#features" className="text-slate hover:text-primary transition">
              Fonctionnalités
            </Link>
            <Link href="#how-it-works" className="text-slate hover:text-primary transition">
              Comment ça marche
            </Link>
            <Link href="/login" className="text-slate hover:text-primary transition">
              Connexion
            </Link>
            <Link href="/register" className="btn-gradient">
              Commencer gratuitement
            </Link>
          </nav>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative pt-32 pb-20 md:pt-40 md:pb-32 overflow-hidden bg-gradient-hero">
        <div className="absolute inset-0 opacity-10">
          <div className="absolute top-20 left-10 w-64 h-64 bg-primary rounded-full blur-3xl"></div>
          <div className="absolute bottom-20 right-10 w-96 h-96 bg-accent rounded-full blur-3xl"></div>
        </div>

        <div className="container mx-auto px-6 relative z-10">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
            className="max-w-4xl mx-auto text-center"
          >
            <h1 className="text-display text-white mb-6 leading-tight">
              Transform your knowledge into stories
            </h1>
            <p className="text-xl md:text-2xl text-gray-300 mb-10 leading-relaxed">
              SIA transforme vos cours en bandes dessinées pédagogiques.
              Apprenez visuellement, mémorisez durablement.
            </p>

            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link href="/register" className="btn-gradient inline-flex items-center justify-center gap-2">
                Essayer gratuitement
                <ArrowRight className="w-5 h-5" />
              </Link>
              <button className="glass text-white px-6 py-3 rounded-lg font-medium hover:bg-white/10 transition">
                Voir un exemple
              </button>
            </div>

            {/* Visual Transformation Demo */}
            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 1, delay: 0.3 }}
              className="mt-16 grid md:grid-cols-3 gap-6 items-center"
            >
              <div className="glass p-6 rounded-xl">
                <BookOpen className="w-12 h-12 text-cyan mb-4 mx-auto" />
                <h3 className="text-white font-semibold mb-2">Votre cours</h3>
                <p className="text-gray-300 text-sm">PDF ou texte</p>
              </div>

              <div className="flex justify-center">
                <Sparkles className="w-8 h-8 text-accent animate-pulse" />
              </div>

              <div className="glass p-6 rounded-xl">
                <GraduationCap className="w-12 h-12 text-gold-light mb-4 mx-auto" />
                <h3 className="text-white font-semibold mb-2">Bande dessinée</h3>
                <p className="text-gray-300 text-sm">Histoire pédagogique illustrée</p>
              </div>
            </motion.div>
          </motion.div>
        </div>
      </section>

      {/* Problem Section */}
      <section className="py-20 bg-surface">
        <div className="container mx-auto px-6">
          <div className="max-w-3xl mx-auto text-center">
            <h2 className="text-h2 text-navy mb-6">
              Les cours traditionnels sont difficiles à mémoriser
            </h2>
            <p className="text-lg text-slate leading-relaxed mb-8">
              Des pages et des pages de texte dense. Aucune image pour ancrer les concepts.
              La motivation qui chute après quelques minutes. Les examens qui approchent.
            </p>
            <p className="text-lg text-primary font-medium">
              Et si apprendre ressemblait à lire une histoire captivante ?
            </p>
          </div>
        </div>
      </section>

      {/* Solution / How It Works */}
      <section id="how-it-works" className="py-20">
        <div className="container mx-auto px-6">
          <div className="text-center mb-16">
            <h2 className="text-h2 text-navy mb-4">Comment fonctionne SIA</h2>
            <p className="text-lg text-slate max-w-2xl mx-auto">
              Un pipeline intelligent qui transforme chaque notion en récit visuel
            </p>
          </div>

          <div className="max-w-4xl mx-auto space-y-12">
            {[
              {
                step: '1',
                title: 'Importez votre cours',
                description: 'PDF, texte collé, ou même une photo. SIA extrait automatiquement le contenu.',
                icon: BookOpen,
              },
              {
                step: '2',
                title: 'Personnalisation automatique',
                description: 'SIA adapte le vocabulaire, la difficulté et le style visuel à votre profil.',
                icon: Zap,
              },
              {
                step: '3',
                title: 'Génération de l\'histoire',
                description: 'Les concepts deviennent des personnages attachants, les notions deviennent des aventures.',
                icon: Sparkles,
              },
              {
                step: '4',
                title: 'Création de la bande dessinée',
                description: '8 scènes illustrées cohérentes, assemblées en un PDF prêt à lire.',
                icon: GraduationCap,
              },
            ].map((item, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, x: i % 2 === 0 ? -20 : 20 }}
                whileInView={{ opacity: 1, x: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.5, delay: i * 0.1 }}
                className="flex gap-6 items-start"
              >
                <div className="flex-shrink-0 w-16 h-16 rounded-full bg-gradient-sia flex items-center justify-center text-white text-2xl font-bold">
                  {item.step}
                </div>
                <div className="flex-1 card-sia">
                  <div className="flex items-start gap-4">
                    <item.icon className="w-8 h-8 text-primary flex-shrink-0 mt-1" />
                    <div>
                      <h3 className="text-xl font-heading font-semibold mb-2 text-navy">
                        {item.title}
                      </h3>
                      <p className="text-slate leading-relaxed">{item.description}</p>
                    </div>
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-gradient-hero">
        <div className="container mx-auto px-6 text-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="max-w-2xl mx-auto"
          >
            <h2 className="text-h2 text-white mb-6">
              Prêt à transformer vos cours en histoires ?
            </h2>
            <p className="text-xl text-gray-300 mb-8">
              Rejoignez les étudiants qui apprennent autrement
            </p>
            <Link href="/register" className="btn-gradient inline-flex items-center gap-2">
              Créer votre première bande dessinée
              <ArrowRight className="w-5 h-5" />
            </Link>
          </motion.div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-12 bg-navy text-gray-400">
        <div className="container mx-auto px-6">
          <div className="flex flex-col md:flex-row justify-between items-center gap-6">
            <div className="flex items-center gap-2">
              <Image src="/logo.png" alt="SIA" width={32} height={32} />
              <span className="font-heading font-bold text-white">SIA</span>
            </div>
            <p className="text-sm">
              © 2024 Story Intelligence Academy. Tous droits réservés.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}
