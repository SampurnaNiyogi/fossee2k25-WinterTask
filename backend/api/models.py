from django.db import models
from django.contrib.auth.models import User

class UploadSummary(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    file_name = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    summary_data = models.JSONField()
    # Add this field to store the rows
    table_data = models.JSONField(default=list) 

    def __str__(self):
        return f"{self.user.username} - {self.file_name}"

    class Meta:
        ordering = ['-uploaded_at']