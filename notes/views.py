from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from django.db.models import Q
from .models import Note, Tag

# Authentication Views
def signup_view(request):
    if request.user.is_authenticated:
        return redirect('note_list')
    
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('note_list')
    else:
        form = UserCreationForm()
    return render(request, 'notes/signup.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('note_list')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                return redirect('note_list')
    else:
        form = AuthenticationForm()
    return render(request, 'notes/login.html', {'form': form})

# Note CRUD Views
@login_required
def note_list(request):
    notes = Note.objects.filter(user=request.user)
    all_tags = Tag.objects.filter(user=request.user)
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        notes = notes.filter(
            Q(title__icontains=search_query) | 
            Q(content__icontains=search_query) |
            Q(tags__name__icontains=search_query)
        ).distinct()
    
    # Filter by tag
    tag_filter = request.GET.get('tag', '')
    if tag_filter:
        notes = notes.filter(tags__name=tag_filter)
    
    context = {
        'notes': notes,
        'all_tags': all_tags,
        'search_query': search_query,
        'tag_filter': tag_filter,
    }
    return render(request, 'notes/note_list.html', context)

@login_required
def note_create(request):
    all_tags = Tag.objects.filter(user=request.user)
    
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        tag_ids = request.POST.getlist('tags')
        new_tags = request.POST.get('new_tags', '')
        
        if title and content:
            note = Note.objects.create(
                title=title,
                content=content,
                user=request.user
            )
            
            # Add selected existing tags
            if tag_ids:
                note.tags.set(tag_ids)
            
            # Create and add new tags
            if new_tags:
                for tag_name in new_tags.split(','):
                    tag_name = tag_name.strip()
                    if tag_name:
                        tag, created = Tag.objects.get_or_create(
                            name=tag_name,
                            user=request.user
                        )
                        note.tags.add(tag)
            
            messages.success(request, 'Note created successfully!')
            return redirect('note_list')
        else:
            messages.error(request, 'Title and content are required!')
    
    return render(request, 'notes/note_form.html', {
        'form_title': 'Create New Note',
        'all_tags': all_tags
    })

@login_required
def note_update(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)
    all_tags = Tag.objects.filter(user=request.user)
    
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        tag_ids = request.POST.getlist('tags')
        new_tags = request.POST.get('new_tags', '')
        
        if title and content:
            note.title = title
            note.content = content
            note.save()
            
            # Update tags
            note.tags.clear()
            if tag_ids:
                note.tags.set(tag_ids)
            
            # Add new tags
            if new_tags:
                for tag_name in new_tags.split(','):
                    tag_name = tag_name.strip()
                    if tag_name:
                        tag, created = Tag.objects.get_or_create(
                            name=tag_name,
                            user=request.user
                        )
                        note.tags.add(tag)
            
            messages.success(request, 'Note updated successfully!')
            return redirect('note_list')
        else:
            messages.error(request, 'Title and content are required!')
    
    return render(request, 'notes/note_form.html', {
        'note': note,
        'form_title': 'Edit Note',
        'all_tags': all_tags,
        'note_tags': note.tags.all()
    })

@login_required
def note_delete(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)
    
    if request.method == 'POST':
        note.delete()
        messages.success(request, 'Note deleted successfully!')
        return redirect('note_list')
    
    return render(request, 'notes/note_confirm_delete.html', {'note': note})
