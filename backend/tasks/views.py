from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from .models import Task, Category
from .serializers import TaskSerializer, CategorySerializer

class CategoryViewSet(viewsets.ModelViewSet):
    serializer_class = CategorySerializer
    
    def get_queryset(self):
        return Category.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'priority', 'category']
    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'due_date', 'priority']
    
    def get_queryset(self):
        queryset = Task.objects.filter(user=self.request.user)
        
        # Filtro por estado especial
        status_filter = self.request.query_params.get('status_filter')
        if status_filter == 'overdue':
            queryset = queryset.filter(due_date__lt=timezone.now(), status__in=['pending', 'in_progress'])
        elif status_filter == 'today':
            today = timezone.now().date()
            queryset = queryset.filter(due_date__date=today)
        
        return queryset.select_related('category')
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def toggle_status(self, request, pk=None):
        task = self.get_object()
        if task.status == 'completed':
            task.status = 'pending'
            task.completed_at = None
        else:
            task.status = 'completed'
            task.completed_at = timezone.now()
        task.save()
        return Response(self.get_serializer(task).data)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        user = request.user
        stats = {
            'total': Task.objects.filter(user=user).count(),
            'pending': Task.objects.filter(user=user, status='pending').count(),
            'in_progress': Task.objects.filter(user=user, status='in_progress').count(),
            'completed': Task.objects.filter(user=user, status='completed').count(),
            'overdue': Task.objects.filter(
                user=user, 
                due_date__lt=timezone.now(), 
                status__in=['pending', 'in_progress']
            ).count()
        }
        return Response(stats)