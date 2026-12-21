from rest_framework import viewsets

from .models import Department, Employee
from .serializers import DepartmentSerializer, EmployeeSerializer


class EmployeeViewSet(viewsets.ModelViewSet):
    """CRUD для сотрудников: list, retrieve, create, update, destroy."""

    # Отдел нужен в каждом объекте — берём его тем же запросом, а не N+1.
    queryset = Employee.objects.select_related("department").order_by("full_name")
    serializer_class = EmployeeSerializer


class DepartmentViewSet(viewsets.ModelViewSet):
    """CRUD для отделов."""

    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
