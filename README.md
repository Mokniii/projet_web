# Gestion des Rendez-vous d'un Cabinet Médical (ESPRIT - 3A27)

Application web de gestion des rendez-vous d'un cabinet médical développée avec le Framework **Django 5.2**, réalisée dans le cadre de l'Atelier Pratique (Chapitre 3 : Dashboard Admin et gestion des données applicatives).

---

## 🏗️ Architecture et Modèles Métier

### Applications
- **AccountApp** : Gestion des comptes et profils utilisateurs
  - `User` : Modèle personnalisé héritant de `AbstractUser`.
  - `Doctor` : Hérite de `User` (héritage multi-tables), identifiant `license_number` (6 caractères uniques), `phone` (8 chiffres), et relation ManyToMany vers `Specialty`.
  - `Patient` : Hérite de `User` (héritage multi-tables), `national_id` (CIN 8 chiffres uniques), `phone` (8 chiffres), et `birth_date` (validateur de date antérieure à aujourd'hui).
  - `Specialty` : Spécialités médicales (`name`).
- **AppointmentApp** : Gestion des rendez-vous médicaux
  - `Appointment` : Entité reliant un `Doctor` et un `Patient`.
    - `appointment_date` : Validée dans `clean()` pour être postérieure à la date et heure actuelles.
    - `status` : Choix textuels (`PENDING` [En attente], `CONFIRMED` [Confirmé], `CANCELLED` [Annulé]).
    - `prescription` : Fichier PDF scanné (`upload_to='prescriptions/'`, validateur `.pdf`).
    - `duration_minutes` : Durée en minutes (par défaut 30).
    - Contrainte d'unicité : un médecin ne peut pas avoir deux rendez-vous à la même date/heure (`UniqueConstraint`).

---

## 🛠️ Dashboard Django Admin

### 1. `AccountApp`
- **SpecialtyAdmin** : `list_display`, `search_fields`, `ordering`.
- **DoctorAdmin** : `list_display` (nom, prénom, licence, téléphone), filtre par spécialité, `search_fields`, `filter_horizontal = ('specialties',)` et champ `license_number` non modifiable après création (`get_readonly_fields`).
- **PatientAdmin** : `list_display`, `search_fields`, `ordering`, `national_id` non modifiable après création, et intégration de **`AppointmentInline`** (`StackedInline`) pour afficher l'historique des consultations directement sur la fiche patient.
- **CustomUserAdmin** : `add_fieldsets` personnalisé pour renseigner prénom, nom et email à la création avec hachage sécurisé du mot de passe.

### 2. `AppointmentApp`
- **AppointmentAdmin** :
  - `list_display = ('appointment_date', 'doctor', 'patient', 'duration_minutes', 'status')`
  - `list_filter` avec filtre personnalisé **`DateRangeFilter`** (critères : *Aujourd'hui*, *Cette semaine*, *À venir*).
  - `search_fields` sur les relations liées (`patient__last_name`, `patient__national_id`, `doctor__last_name`, `doctor__license_number`).
  - `autocomplete_fields = ('doctor', 'patient')`.
  - `ordering = ('-appointment_date',)`.
  - `readonly_fields = ('created_at', 'updated_at')`.
  - Organisation en `fieldsets` : *Participants*, *Planification*, *Dossier*, *Suivi*.
  - **Actions en masse** :
    - *« Confirmer les rendez-vous sélectionnés »*
    - *« Annuler les rendez-vous sélectionnés »*

---

## 👥 Rôles et Permissions

- **Superutilisateur** : Accès complet à toutes les fonctionnalités et configurations.
  - **Identifiant** : `admin`
  - **Mot de passe** : `admin`
- **Groupe `Secrétaires`** :
  - Permissions attribuées : `view`, `add`, `change` sur `Appointment` et `view` sur `Doctor`, `Patient`, `Specialty` (aucune permission `delete`).
- **Compte Staff `secretaire1`** : Membre du groupe `Secrétaires` avec statut équipe activé.
  - **Identifiant** : `secretaire1`
  - **Mot de passe** : `secretaire123`

---

## 🚀 Installation et Lancement

1. **Activer l'environnement virtuel** :
   ```bash
   .\.venv\Scripts\activate
   ```

2. **Appliquer les migrations** :
   ```bash
   python manage.py migrate
   ```

3. **(Optionnel) Réinitialiser / charger les données de test** :
   ```bash
   python manage.py seed_data
   ```
   *Ce script insère automatiquement 5 spécialités, 5 médecins, 5 patients, 10 rendez-vous, le groupe Secrétaires, et les comptes d'accès.*

4. **Lancer les tests unitaires** :
   ```bash
   python manage.py test
   ```

5. **Démarrer le serveur local** :
   ```bash
   python manage.py runserver
   ```
   Rendez-vous sur [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/) pour accéder au tableau de bord.
