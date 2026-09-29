from django.urls import path

#from blog.views import home_page_view
from . import views 


urlpatterns = [
    path("", views.index, name="index"),
    path('posts/', views.post_list_view),
]