from django.contrib import admin
from .models import Category, Medicine

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)

    class Meta:
        verbose_name_plural = "Categories"

@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = ('name','category','price','stock','status','expiry_date')
    list_filter = ('category','status')
