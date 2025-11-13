from django.contrib import admin
from .models import Product, Category

@admin.action(description='Mark selected products as promoted')
def make_promoted(modeladmin, request, queryset):
    queryset.update(is_promoted=True)

@admin.action(description='Mark selected products as not promoted')
def make_not_promoted(modeladmin, request, queryset):
    queryset.update(is_promoted=False)

class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'is_promoted', 'status', 'date_added')
    list_editable = ('is_promoted',)
    list_filter = ('category', 'is_promoted', 'status')
    actions = [make_promoted, make_not_promoted]

class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

admin.site.register(Product, ProductAdmin)
admin.site.register(Category, CategoryAdmin)
