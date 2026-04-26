from django.contrib import admin
from .models import Utilisateur, Projet, Tache

admin.site.register(Utilisateur)
admin.site.register(Projet)
admin.site.register(Tache)