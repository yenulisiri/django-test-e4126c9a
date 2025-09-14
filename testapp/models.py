from django.db import models
from django.contrib.auth.models import User

class Todo(models.Model):
    title = models.CharField(max_length=200, blank=False, null=False)
    done = models.BooleanField(default=False)

    def __str__(self):
        return self.title

    def toggle(self):
        self.done = not self.done
        self.save()

    def is_done(self):
        return self.done

    def get_title(self):
        return self.title

    def clean(self):
        if not self.title.strip():
            raise ValidationError("Todo title cannot be empty or whitespace-only.")
    
    class Meta:
        verbose_name = "Todo"
        verbose_name_plural = "Todos"