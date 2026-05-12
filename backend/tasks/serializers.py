from rest_framework import serializers
from .models import Task, Category
from django.contrib.auth.models import User

class CategorySerializer(serializers.ModelSerializer):
    task_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = ['id', 'name', 'color', 'task_count', 'created_at']
        read_only_fields = ['user']
    
    def get_task_count(self, obj):
        return obj.tasks.filter(status__in=['pending', 'in_progress']).count()

class TaskSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    category_color = serializers.CharField(source='category.color', read_only=True)
    
    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'priority', 'status',
            'due_date', 'completed_at', 'category', 'category_name',
            'category_color', 'created_at', 'updated_at'
        ]
        read_only_fields = ['user', 'completed_at']
    
    def validate(self, data):
        # Validación personalizada
        if data.get('status') == 'completed' and not self.instance:
            from django.utils import timezone
            data['completed_at'] = timezone.now()
        return data