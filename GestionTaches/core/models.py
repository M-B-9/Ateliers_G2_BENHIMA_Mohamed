from django.db import models
from django.contrib.auth.models import User

class Utilisateur(models.Model):
    nom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    mot_de_passe = models.CharField(max_length=255)

    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('user', 'User'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')

    STATUT_CHOICES = [
        ('actif', 'Actif'),
        ('inactif', 'Inactif'),
    ]
    statut = models.CharField(max_length=10, choices=STATUT_CHOICES, default='actif')

    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nom


class Projet(models.Model):
    PRIORITE_CHOICES = [
        ('basse', 'Low'),
        ('moyenne', 'Medium'),
        ('haute', 'High'),
    ]

    STATUT_CHOICES = [
        ('planifié', 'Planned'),
        ('en cours', 'In progress'),
        ('en pause', 'Paused'),
        ('terminé', 'Completed'),
    ]

    nom = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    couleur = models.CharField(max_length=20, default='#00d9a3')
    priorite = models.CharField(max_length=10, choices=PRIORITE_CHOICES, default='moyenne')
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='planifié')
    date_debut = models.DateField(null=True, blank=True)
    date_fin = models.DateField(null=True, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projets_crees')
    utilisateurs_assignes = models.ManyToManyField(User, blank=True, related_name='projets_assignes')

    def __str__(self):
        return self.nom


class Tache(models.Model):
    PRIORITE_CHOICES = [
        ('basse', 'Low'),
        ('moyenne', 'Medium'),
        ('haute', 'High'),
    ]

    STATUT_CHOICES = [
        ('a_faire', 'To do'),
        ('en_cours', 'In progress'),
        ('terminee', 'Done'),
    ]

    titre = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    priorite = models.CharField(max_length=10, choices=PRIORITE_CHOICES, default='moyenne', blank=True)
    statut = models.CharField(max_length=10, choices=STATUT_CHOICES, default='a_faire')

    date_creation = models.DateTimeField(auto_now_add=True)
    date_echeance = models.DateField(null=True, blank=True)

    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='taches_crees')
    utilisateurs_assignes = models.ManyToManyField(User, blank=True, related_name='taches_assignees')
    projet = models.ForeignKey(Projet, on_delete=models.CASCADE, null=True, blank=True, related_name='taches')

    def __str__(self):
        return self.titre
