from django.urls import path, reverse_lazy
from . import views
from django.contrib.auth import views as auth_views
from .views import AvatarUploadView
from django_altcha_widget import AltchaChallengeView

app_name = "users"

urlpatterns = [
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path('profile/<str:username>/', views.ProfileView.as_view(), name='profile'),
    path('settings/', views.SettingsView.as_view(), name='settings'),
    path('settings/delete-account/', views.DeleteAccountView.as_view(), name='delete_account'),
    path('settings/avatar/', AvatarUploadView.as_view(), name='avatar_upload'),
    path('send-otp/', views.send_otp_view, name='send_otp'),
    path('settings/send-email-otp/', views.send_email_change_otp, name='send_email_change_otp'),
    path('settings/send-password-otp/', views.send_password_reset_otp, name='send_password_reset_otp'),
    path('password-reset/', auth_views.PasswordResetView.as_view(
        template_name='users/pages/password_reset_form.html',
        email_template_name='users/emails/password_reset_email.html',
        subject_template_name='users/emails/password_reset_subject.txt',
        success_url=reverse_lazy('users:password_reset_done')
        ), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='users/pages/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='users/pages/password_reset_confirm.html', success_url=reverse_lazy('users:password_reset_complete')), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='users/pages/password_reset_complete.html'), name='password_reset_complete'),
    path('altcha/challenge/', AltchaChallengeView.as_view(), name='altcha_challenge'),
]