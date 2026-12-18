from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='report_index'),
    path('reports/', views.report_list, name='report_list'),
    path('reports/create/', views.report_create, name='report_create'),
    path('reports/<int:pk>/', views.report_detail, name='report_detail'),
    path('reports/<int:pk>/edit/', views.report_update, name='report_update'),
    path('reports/<int:pk>/delete/', views.report_delete, name='report_delete'),
    path('reports/<int:pk>/pdf/', views.report_pdf, name='report_pdf'),
    path('patients/<str:reg_no>/reports/', views.patient_reports, name='patient_reports'),
]
