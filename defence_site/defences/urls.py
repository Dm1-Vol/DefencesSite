from django.urls import path
from . import views
from django.contrib.auth.decorators import login_required

urlpatterns = [
    path('', views.list_view, name='list'),
    path('defence/<int:pk>/', views.defence_detail_view, name='defence_detail'),
    path('create/', login_required(views.create_view, login_url='login'), name='create'),
    path('edit/<int:pk>/', login_required(views.edit_view, login_url='login'), name='edit'),
    path('delete/<int:pk>/', login_required(views.delete_view, login_url='login'), name='delete'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('councils/', views.council_list_view, name='council_list'),
    path('councils/create/', views.council_create_view, name='council_create'),
    path('councils/edit/<int:pk>/', views.council_edit_view, name='council_edit'),
    path('councils/delete/<int:pk>/', views.council_delete_view, name='council_delete'),
]