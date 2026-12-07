from django.urls import path
from . import views
urlpatterns=[path('overview/',views.overview),path('allocation/',views.allocation),path('enrollments/',views.enrollments),path('enrollments/<int:pk>/',views.attendance),path('employees/',views.employees),path('employees/preview/',views.employee_import),path('employees/commit/',views.employee_import_commit)]
from . import management_api as management
urlpatterns += [path('planning/',management.planning),path('eligibility/',management.eligibility),path('enrollments/<int:pk>/cancel/',management.cancel),path('metrics/',management.metrics),path('exports/excel/',management.excel),path('exports/invitations/',management.pdf)]
