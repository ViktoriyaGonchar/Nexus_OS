"""
File management models for NexusOS.
"""

from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import FileExtensionValidator
import os

User = get_user_model()


def user_file_path(instance, filename):
    """Generate file path for user uploads."""
    return f'files/{instance.uploaded_by.username}/{filename}'


class FileCategory(models.Model):
    """
    Categories for organizing files.
    """
    
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'File Category'
        verbose_name_plural = 'File Categories'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class File(models.Model):
    """
    File upload model.
    """
    
    name = models.CharField(max_length=255)
    original_filename = models.CharField(max_length=255)
    file = models.FileField(
        upload_to=user_file_path,
        validators=[
            FileExtensionValidator(allowed_extensions=[
                'pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx',
                'txt', 'csv', 'jpg', 'jpeg', 'png', 'gif', 'zip', 'rar'
            ])
        ]
    )
    file_type = models.CharField(max_length=50, blank=True)
    file_size = models.BigIntegerField()  # Size in bytes
    category = models.ForeignKey(FileCategory, on_delete=models.SET_NULL, null=True, blank=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='uploaded_files')
    description = models.TextField(blank=True)
    tags = models.CharField(max_length=200, blank=True)
    is_public = models.BooleanField(default=False)
    download_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'File'
        verbose_name_plural = 'Files'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['uploaded_by', '-created_at']),
            models.Index(fields=['category', '-created_at']),
            models.Index(fields=['file_type', '-created_at']),
        ]
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if self.file:
            # Set file size
            self.file_size = self.file.size
            # Set file type from extension
            ext = os.path.splitext(self.original_filename)[1].lower().lstrip('.')
            self.file_type = ext
        super().save(*args, **kwargs)
    
    @property
    def size_display(self):
        """Human-readable file size."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if self.file_size < 1024.0:
                return f"{self.file_size:.2f} {unit}"
            self.file_size /= 1024.0
        return f"{self.file_size:.2f} TB"


class FileShare(models.Model):
    """
    File sharing model for access control.
    """
    
    file = models.ForeignKey(File, on_delete=models.CASCADE, related_name='shares')
    shared_with = models.ForeignKey(User, on_delete=models.CASCADE, related_name='shared_files')
    permission = models.CharField(
        max_length=10,
        choices=[('read', 'Read'), ('write', 'Write')],
        default='read'
    )
    shared_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='shared_by_me')
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'File Share'
        verbose_name_plural = 'File Shares'
        unique_together = ['file', 'shared_with']
    
    def __str__(self):
        return f"{self.file.name} shared with {self.shared_with.username}"
