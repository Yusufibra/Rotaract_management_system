from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from django.contrib.auth.views import LogoutView
from .views import process_payment

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('select-role/', views.select_role_view, name='select_role'),

    # Password reset views
    path('password-reset/', auth_views.PasswordResetView.as_view(template_name='password_reset.html'), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='password_reset_complete.html'), name='password_reset_complete'),

    # Finances
    path('finances/', views.finances_view, name='finances'),
    path('finances/paid-dues/', views.paid_dues_view, name='paid_dues'),
    path('finances/pending-dues/', views.pending_dues_view, name='pending_dues'),
    path('finances/donations/', views.donations_view, name='donations'),
    path('finances/trf-donations/', views.trf_donations_view, name='trf_donations'),
    path('finances/update/', views.update_finances, name='update_finances'),
    path('pay-dues/', views.pay_dues, name='pay_dues'),
    path('make-donation/', views.make_donation, name='make_donation'),
    path("process-payment/", process_payment, name="process_payment"),
       



    # Events & Notes
    path('events/', views.events_view, name='events'),
    path('events/create/', views.create_event, name='create_event'),
    path('calendar/', views.calendar_view, name='calendar'),
    path('about/', views.about_view, name='about'),
    path('notes/', views.notes_list, name='notes_list'),
    path('notes/add/', views.add_note, name='add_note'),
    path('secretary/dashboard/', views.secretary_dashboard, name='secretary_dashboard'),
    path('pay-dues/', views.pay_dues, name='pay_dues'),
    path('make-donation/', views.make_donation, name='make_donation'),



]
