from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST
from .models import Tache, Projet


def _is_admin(user):
    return user.is_authenticated and user.is_staff


@login_required
def dashboard(request):
    if request.user.is_staff:
        taches = Tache.objects.all()
        projets = Projet.objects.all()
    else:
        taches = request.user.taches_assignees.all()
        projets = request.user.projets_assignes.all()

    template = 'dashboard_admin.html' if request.user.is_staff else 'dashboard_user.html'
    return render(request, template, {
        'taches': taches,
        'projets': projets,
        'taches_en_cours': taches.filter(statut='en_cours').count(),
        'taches_terminees': taches.filter(statut='terminee').count(),
        'projets_en_cours': projets.filter(statut='en cours').count(),
        'projets_termines': projets.filter(statut='terminé').count(),
    })


@login_required
def ajouter_tache(request):
    if request.method == 'POST':
        projet_id = request.POST.get('projet')
        projet = Projet.objects.filter(pk=projet_id).first() if projet_id else None

        tache = Tache.objects.create(
            titre=request.POST.get('titre', ''),
            description=request.POST.get('description', ''),
            priorite=request.POST.get('priorite', 'moyenne'),
            statut=request.POST.get('statut', 'a_faire'),
            utilisateur=request.user,
            projet=projet,
        )

        user_ids = request.POST.getlist('assignes')
        if user_ids:
            assigned_users = User.objects.filter(id__in=user_ids)
            tache.utilisateurs_assignes.set(assigned_users)
            if projet:
                projet.utilisateurs_assignes.add(*assigned_users)

        return redirect('tasks_list')

    return render(request, 'add_task.html', {
        'all_users': User.objects.all(),
        'all_projects': Projet.objects.all(),
    })


@login_required
def ajouter_projet(request):
    if request.method == 'POST':
        projet = Projet.objects.create(
            nom=request.POST.get('nom', ''),
            description=request.POST.get('description', ''),
            couleur=request.POST.get('couleur', '#00d9a3'),
            priorite=request.POST.get('priorite', 'moyenne'),
            statut=request.POST.get('statut', 'planifié'),
            date_debut=request.POST.get('date_debut') or None,
            date_fin=request.POST.get('date_fin') or None,
            utilisateur=request.user,
        )
        return redirect('project_detail', pk=projet.pk)

    return render(request, 'add_project.html')


@login_required
def my_projects(request):
    query = request.GET.get('q', '').strip()
    sort = request.GET.get('sort', 'nom')
    projets = request.user.projets_assignes.all()

    if query:
        projets = projets.filter(nom__icontains=query)

    allowed_sorts = {'nom', 'priorite', 'couleur', 'statut', '-date_creation'}
    if sort in allowed_sorts:
        projets = projets.order_by(sort)
    else:
        projets = projets.order_by('nom')

    return render(request, 'my_projects.html', {
        'projets': projets,
        'query': query,
        'sort': sort,
    })


@login_required
def my_project_detail(request, pk):
    projet = get_object_or_404(request.user.projets_assignes, pk=pk)
    return render(request, 'my_project_detail.html', {
        'projet': projet,
        'taches': projet.taches.all(),
        'assignes': projet.utilisateurs_assignes.all(),
    })


@login_required
def account(request):
    return render(request, 'account.html', {
        'target': request.user,
        'error': None,
    })


@login_required
@require_POST
def update_account(request):
    user = request.user
    username = request.POST.get('username', '').strip()
    email = request.POST.get('email', '').strip()

    if username and username != user.username:
        if User.objects.filter(username=username).exclude(pk=user.pk).exists():
            return render(request, 'account.html', {
                'target': user,
                'error': 'Username already taken.',
            })
        user.username = username

    user.email = email
    user.save()
    return redirect('account')


@login_required
@require_POST
def update_account_password(request):
    password = request.POST.get('password', '')
    if password:
        request.user.set_password(password)
        request.user.save()
        from django.contrib.auth import update_session_auth_hash
        update_session_auth_hash(request, request.user)
    return redirect('account')


@login_required
@require_POST
def update_account_status(request):
    request.user.is_active = request.POST.get('status') == 'active'
    request.user.save()
    return redirect('account')


@login_required
def my_tasks(request):
    query = request.GET.get('q', '').strip()
    sort = request.GET.get('sort', 'titre')
    taches = request.user.taches_assignees.select_related('projet')

    if query:
        taches = taches.filter(titre__icontains=query)

    allowed_sorts = {'titre', 'priorite', 'statut', '-date_creation'}
    if sort in allowed_sorts:
        taches = taches.order_by(sort)
    else:
        taches = taches.order_by('titre')

    return render(request, 'my_tasks.html', {
        'taches': taches,
        'query': query,
        'sort': sort,
    })


@login_required
def my_task_detail(request, pk):
    tache = get_object_or_404(request.user.taches_assignees, pk=pk)
    return render(request, 'my_task_detail.html', {
        'tache': tache,
        'assignes': tache.utilisateurs_assignes.all(),
        'statut_choices': Tache.STATUT_CHOICES,
        'priorite_choices': Tache.PRIORITE_CHOICES,
    })


@login_required
@require_POST
def update_my_task(request, pk):
    tache = get_object_or_404(request.user.taches_assignees, pk=pk)

    titre = request.POST.get('titre', '').strip()
    if titre:
        tache.titre = titre

    tache.description = request.POST.get('description', tache.description)

    statut = request.POST.get('statut')
    if statut in dict(Tache.STATUT_CHOICES):
        tache.statut = statut

    priorite = request.POST.get('priorite')
    if priorite in dict(Tache.PRIORITE_CHOICES):
        tache.priorite = priorite

    tache.save()
    return redirect('my_task_detail', pk=pk)


@user_passes_test(_is_admin)
def projects_list(request):
    query = request.GET.get('q', '').strip()
    sort = request.GET.get('sort', 'nom')
    projets = Projet.objects.all()

    if query:
        projets = projets.filter(nom__icontains=query)

    allowed_sorts = {'nom', 'priorite', 'couleur', 'statut', '-date_creation'}
    if sort in allowed_sorts:
        projets = projets.order_by(sort)
    else:
        projets = projets.order_by('nom')

    return render(request, 'projects.html', {
        'projets': projets,
        'query': query,
        'sort': sort,
    })


@user_passes_test(_is_admin)
def project_detail(request, pk):
    projet = get_object_or_404(Projet, pk=pk)
    return render(request, 'project_detail.html', {
        'projet': projet,
        'taches': projet.taches.all(),
        'assignes': projet.utilisateurs_assignes.all(),
        'all_users': User.objects.all(),
        'statut_choices': Projet.STATUT_CHOICES,
        'priorite_choices': Projet.PRIORITE_CHOICES,
    })


@user_passes_test(_is_admin)
@require_POST
def delete_project(request, pk):
    projet = get_object_or_404(Projet, pk=pk)
    projet.delete()
    return redirect('projects_list')


@user_passes_test(_is_admin)
@require_POST
def update_project_details(request, pk):
    projet = get_object_or_404(Projet, pk=pk)
    statut = request.POST.get('statut')
    if statut in dict(Projet.STATUT_CHOICES):
        projet.statut = statut
    priorite = request.POST.get('priorite')
    if priorite in dict(Projet.PRIORITE_CHOICES):
        projet.priorite = priorite
    projet.save()
    return redirect('project_detail', pk=pk)


@user_passes_test(_is_admin)
@require_POST
def update_project_dates(request, pk):
    projet = get_object_or_404(Projet, pk=pk)
    projet.date_debut = request.POST.get('date_debut') or None
    projet.date_fin = request.POST.get('date_fin') or None
    projet.save()
    return redirect('project_detail', pk=pk)


@user_passes_test(_is_admin)
@require_POST
def update_project_assignees(request, pk):
    projet = get_object_or_404(Projet, pk=pk)
    user_ids = request.POST.getlist('assignes')
    projet.utilisateurs_assignes.set(User.objects.filter(id__in=user_ids))
    return redirect('project_detail', pk=pk)


@user_passes_test(_is_admin)
def tasks_list(request):
    query = request.GET.get('q', '').strip()
    sort = request.GET.get('sort', 'titre')
    taches = Tache.objects.select_related('projet').all()

    if query:
        taches = taches.filter(titre__icontains=query)

    allowed_sorts = {'titre', 'priorite', 'statut', '-date_creation'}
    if sort in allowed_sorts:
        taches = taches.order_by(sort)
    else:
        taches = taches.order_by('titre')

    return render(request, 'tasks.html', {
        'taches': taches,
        'query': query,
        'sort': sort,
    })


@user_passes_test(_is_admin)
def task_detail(request, pk):
    tache = get_object_or_404(Tache, pk=pk)
    return render(request, 'task_detail.html', {
        'tache': tache,
        'assignes': tache.utilisateurs_assignes.all(),
        'all_users': User.objects.all(),
        'all_projects': Projet.objects.all(),
        'statut_choices': Tache.STATUT_CHOICES,
        'priorite_choices': Tache.PRIORITE_CHOICES,
    })


@user_passes_test(_is_admin)
def users_list(request):
    query = request.GET.get('q', '').strip()
    users = User.objects.all().order_by('username')
    if query:
        users = users.filter(username__icontains=query)
    return render(request, 'users.html', {'users': users, 'query': query})


@user_passes_test(_is_admin)
def user_detail(request, pk):
    target = get_object_or_404(User, pk=pk)
    return render(request, 'user_detail.html', {
        'target': target,
        'taches': target.taches_assignees.all(),
    })


@user_passes_test(_is_admin)
def add_user(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')

        if not username or not password:
            return render(request, 'add_user.html', {
                'error': 'Username and password are required.',
                'username': username,
                'email': email,
            })

        if User.objects.filter(username=username).exists():
            return render(request, 'add_user.html', {
                'error': 'Username already taken.',
                'username': username,
                'email': email,
            })

        user = User.objects.create_user(username=username, email=email, password=password)
        return redirect('user_detail', pk=user.pk)

    return render(request, 'add_user.html')


@user_passes_test(_is_admin)
@require_POST
def update_user(request, pk):
    target = get_object_or_404(User, pk=pk)
    username = request.POST.get('username', '').strip()
    email = request.POST.get('email', '').strip()
    if username and username != target.username and not User.objects.filter(username=username).exclude(pk=pk).exists():
        target.username = username
    target.email = email
    target.save()
    return redirect('user_detail', pk=pk)


@user_passes_test(_is_admin)
@require_POST
def update_user_status(request, pk):
    target = get_object_or_404(User, pk=pk)
    if target.pk != request.user.pk:
        target.is_active = request.POST.get('status') == 'active'
        target.save()
    return redirect('user_detail', pk=pk)


@user_passes_test(_is_admin)
@require_POST
def update_user_password(request, pk):
    target = get_object_or_404(User, pk=pk)
    password = request.POST.get('password', '')
    if password:
        target.set_password(password)
        target.save()
    return redirect('user_detail', pk=pk)


@user_passes_test(_is_admin)
@require_POST
def delete_user(request, pk):
    target = get_object_or_404(User, pk=pk)
    if target.pk == request.user.pk:
        return redirect('user_detail', pk=pk)
    target.delete()
    return redirect('users_list')


@user_passes_test(_is_admin)
@require_POST
def delete_task(request, pk):
    tache = get_object_or_404(Tache, pk=pk)
    projet_pk = tache.projet.pk if tache.projet else None
    tache.delete()
    if projet_pk:
        return redirect('project_detail', pk=projet_pk)
    return redirect('tasks_list')


@user_passes_test(_is_admin)
@require_POST
def update_task(request, pk):
    tache = get_object_or_404(Tache, pk=pk)

    if 'titre' in request.POST:
        titre = request.POST.get('titre', '').strip()
        if titre:
            tache.titre = titre

    if 'description' in request.POST:
        tache.description = request.POST.get('description', '')

    if 'projet' in request.POST:
        projet_id = request.POST.get('projet')
        tache.projet = Projet.objects.filter(pk=projet_id).first() if projet_id else None

    statut = request.POST.get('statut')
    if statut in dict(Tache.STATUT_CHOICES):
        tache.statut = statut

    priorite = request.POST.get('priorite')
    if priorite in dict(Tache.PRIORITE_CHOICES):
        tache.priorite = priorite

    tache.save()

    if 'assignes' in request.POST:
        user_ids = request.POST.getlist('assignes')
        assigned_users = User.objects.filter(id__in=user_ids)
        tache.utilisateurs_assignes.set(assigned_users)
        if tache.projet:
            tache.projet.utilisateurs_assignes.add(*assigned_users)

    next_url = request.POST.get('next')
    if next_url == 'project' and tache.projet:
        return redirect('project_detail', pk=tache.projet.pk)
    return redirect('task_detail', pk=pk)
