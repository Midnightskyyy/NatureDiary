from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('catalog/', views.catalog, name='catalog'),
    path('species/<int:pk>/', views.species_detail, name='species_detail'),
    path('quizzes/', views.quiz_list, name='quiz_list'),
    path('quizzes/<int:pk>/', views.quiz_detail, name='quiz_detail'),
    path('add-observation/', views.add_observation, name='add_observation'),
    path('friends/', views.friends_list, name='friends_list'),
    path('friends/add/<int:user_id>/', views.add_friend, name='add_friend'),
    path('achievements/', views.achievements_page, name='achievements'),
    path('chat/<int:user_id>/', views.chat_view, name='chat_view'),
]