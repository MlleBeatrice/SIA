# Imọlẹ — Rapport de Validation pour SIA

## 1. Configuration testée

| Paramètre | Valeur |
|-----------|--------|
| Modèle texte | gpt-5.6-luna |
| Modèle image | imole-image |
| Base URL | https://api.imole.app/v1 |
| Date du test | _(à remplir)_ |
| Image workflow | retro_anime |
| Image resolution | hd |

---

## 2. Test texte

| Critère | Résultat |
|---------|----------|
| Réponse reçue | _(à remplir)_ |
| Latence | _(à remplir)_ s |
| Cohérence | _(à remplir)_ |
| Langue française | _(à remplir)_ |
| Erreurs | _(à remplir)_ |

**Réponse obtenue :**
> _(à remplir)_

---

## 3. Structured output

| Critère | Résultat |
|---------|----------|
| JSON valide | _(à remplir)_ |
| Schéma respecté | _(à remplir)_ |
| Types corrects | _(à remplir)_ |
| Nombre d'éléments | _(à remplir)_ |
| Formule présente | _(à remplir)_ |
| Formule fidèle | _(à remplir)_ |
| Latence | _(à remplir)_ s |

**JSON obtenu :**
```json
(à remplir)
```

---

## 4. Génération image

| Critère | Résultat |
|---------|----------|
| Image générée | _(à remplir)_ |
| Qualité visuelle | _(à remplir)_ /5 |
| Respect du prompt | _(à remplir)_ /5 |
| Style manga | _(à remplir)_ /5 |
| Texte indésirable présent | _(à remplir)_ OUI/NON |
| Latence | _(à remplir)_ s |

**Notes visuelles :**
> _(à remplir)_

---

## 5. Cohérence personnage

Évaluation sur 3 scènes du même personnage (seed identique) :

| Critère | Scène 1 vs 2 | Scène 1 vs 3 | Scène 2 vs 3 |
|---------|-------------|-------------|-------------|
| Visage | /5 | /5 | /5 |
| Cheveux | /5 | /5 | /5 |
| Vêtements | /5 | /5 | /5 |
| Proportions | /5 | /5 | /5 |
| Style | /5 | /5 | /5 |
| **Cohérence globale** | **/5** | **/5** | **/5** |

**Notes :**
> _(à remplir)_

**Le seed améliore-t-il la cohérence ?**
> _(à remplir)_

**L'API supporte-t-elle des images de référence pour la cohérence ?**
> Oui — via le workflow `identity_edit` avec des images de référence.

---

## 6. Coût observé

| Opération | Coût estimé |
|-----------|-------------|
| 1 requête texte (Luna) | 0.5 - 1 cauri |
| 1 requête image | 5 cauris |
| Total tests effectués | _(à remplir)_ cauris |

---

## 7. Problèmes rencontrés

- _(à remplir après les tests)_

---

## 8. Limites identifiées

- _(à remplir après les tests)_

---

## 9. Verdict

| Capacité | Statut |
|----------|--------|
| Génération texte | _(PASS / PARTIAL / FAIL / NOT TESTED)_ |
| Structured output (JSON) | _(PASS / PARTIAL / FAIL / NOT TESTED)_ |
| Génération image manga | _(PASS / PARTIAL / FAIL / NOT TESTED)_ |
| Cohérence personnage | _(PASS / PARTIAL / FAIL / NOT TESTED)_ |
| Respect "no text" | _(PASS / PARTIAL / FAIL / NOT TESTED)_ |

### Recommandation

_(À remplir après les tests)_

- [ ] **A.** Imọlẹ peut être le provider P0 principal.
- [ ] **B.** Imọlẹ peut être utilisé pour certaines tâches mais pas toutes.
- [ ] **C.** Imọlẹ ne convient pas suffisamment au P0.

---

## Notes

- L'API Imọlẹ est compatible OpenAI (Chat Completions + Image Generations).
- Elle supporte le paramètre `seed` pour la reproductibilité.
- Elle supporte les images de référence (identity_edit, outfit_transfer).
- Les workflows manga pertinents pour SIA : `retro_anime`, `cinematic`, `auto`.
- Coût : texte ~0.5-1 cauri/requête, image ~5 cauris/requête.
