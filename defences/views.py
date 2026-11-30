from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from .models import Defence, DissertationCouncil, DefenceDocument
from django.forms import ModelForm
from django import forms
from django.contrib.auth import authenticate, login, logout


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('list')
        else:
            return render(request, 'defences/login.html', {'error': 'Неверное имя пользователя или пароль'})
    return render(request, 'defences/login.html')


def logout_view(request):
    logout(request)
    return redirect('list')


class DefenceForm(ModelForm):
    class Meta:
        model = Defence
        fields = ['council', 'title', 'defence_type', 'defence_date', 'status', 'author']  # Добавили council
        widgets = {
            'defence_date': forms.DateInput(attrs={'type': 'date'}),
            'title': forms.Textarea(attrs={'rows': 3}),
        }

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.full_clean()
        if commit:
            instance.save()
        return instance


class CouncilForm(ModelForm):
    class Meta:
        model = DissertationCouncil
        fields = ['code', 'specialty', 'chairman', 'secretary']
        widgets = {
            'code': forms.TextInput(attrs={'placeholder': 'Например: 24.1.001.01'}),
        }

def list_view(request):
    defences = Defence.objects.all()
    councils = DissertationCouncil.objects.all()

    # Получаем параметры фильтрации из URL (GET-запрос)
    council_id = request.GET.get('council')
    status = request.GET.get('status')
    search = request.GET.get('search')

    if council_id:
        defences = defences.filter(council_id=council_id)
    if status:
        defences = defences.filter(status=status)
    if search:
        # Ищем по названию ИЛИ автору
        from django.db.models import Q
        defences = defences.filter(Q(title__icontains=search) | Q(author__icontains=search))

    context = {
        'defences': defences,
        'councils': councils,
        'current_status': status,
        'current_council': council_id,
        'search_query': search,
    }
    return render(request, 'defences/list.html', context)


def defence_detail_view(request, pk):
    defence = get_object_or_404(Defence, pk=pk)
    documents = defence.documents.all()
    return render(request, 'defences/detail.html', {
        'defence': defence,
        'documents': documents
    })


def create_view(request):
    if request.method == 'POST':
        form = DefenceForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('list')
    else:
        form = DefenceForm()
    return render(request, 'defences/form.html', {'form': form, 'title': 'Добавить защиту'})


def edit_view(request, pk):
    defence = get_object_or_404(Defence, pk=pk)
    if request.method == 'POST':
        form = DefenceForm(request.POST, instance=defence)
        if form.is_valid():
            form.save()
            return redirect('list')
    else:
        form = DefenceForm(instance=defence)
    return render(request, 'defences/form.html', {'form': form, 'title': 'Редактировать защиту'})


def delete_view(request, pk):
    defence = get_object_or_404(Defence, pk=pk)
    if request.method == 'POST':
        defence.delete()
        return redirect('list')
    return render(request, 'defences/confirm_delete.html', {'defence': defence})

def council_list_view(request):
    councils = DissertationCouncil.objects.all()
    return render(request, 'defences/council_list.html', {'councils': councils})

def council_create_view(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.method == 'POST':
        form = CouncilForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('council_list')
    else:
        form = CouncilForm()
    return render(request, 'defences/council_form.html', {'form': form, 'title': 'Добавить диссовет'})

def council_edit_view(request, pk):
    if not request.user.is_authenticated:
        return redirect('login')
    council = get_object_or_404(DissertationCouncil, pk=pk)
    if request.method == 'POST':
        form = CouncilForm(request.POST, instance=council)
        if form.is_valid():
            form.save()
            return redirect('council_list')
    else:
        form = CouncilForm(instance=council)
    return render(request, 'defences/council_form.html', {'form': form, 'title': 'Редактировать диссовет'})

def council_delete_view(request, pk):
    if not request.user.is_authenticated:
        return redirect('login')
    council = get_object_or_404(DissertationCouncil, pk=pk)
    if request.method == 'POST':
        council.delete()
        return redirect('council_list')
    return render(request, 'defences/confirm_delete.html', {'defence': council, 'is_council': True})