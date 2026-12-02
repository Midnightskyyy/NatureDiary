from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('catalog/', views.catalog, name='catalog'),
    path('species/<int:pk>/', views.species_detail, name='species_detail'),
    path('species/create/', views.create_species, name='create_species'),
    path('collections/', views.collections_list, name='collections'),
    path('collections/<int:pk>/', views.collection_detail, name='collection_detail'),
    path('diary/', views.diary, name='diary'),
    path('diary/add/', views.add_observation, name='add_observation'),
    path('diary/delete/<int:pk>/', views.delete_observation, name='delete_observation'),
    path('quizzes/results/<int:pk>/', views.quiz_result, name='quiz_result'),
    path('quizzes/', views.quiz_list, name='quiz_list'),
    path('quizzes/<int:pk>/', views.quiz_detail, name='quiz_detail'),
    path('friends/', views.friends_list, name='friends_list'),
    path('friends/request/<int:user_id>/', views.send_friend_request, name='send_friend_request'),
    path('friends/accept/<int:request_id>/', views.accept_friend_request, name='accept_friend_request'),
    path('friends/reject/<int:request_id>/', views.reject_friend_request, name='reject_friend_request'),
    path('notifications/', views.notifications, name='notifications'),
    path('chats/', views.chat_list, name='chat_list'),
    path('chat/<int:user_id>/', views.chat_view, name='chat_view'),
    path('achievements/', views.achievements_page, name='achievements'),
    path('search/', views.search, name='search'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/points/', views.point_history, name='point_history'),
    path('profile/<str:username>/', views.profile_view, name='user_profile'),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)