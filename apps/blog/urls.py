from django.urls import path

#from blog.views import home_page_view
from . import views 


urlpatterns = [
    path("", views.home_page_view),
    path('posts/', views.post_list_view),
]