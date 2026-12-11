from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import BaseUserCreationForm, UserChangeForm

from .models import (
    Cart,
    Category,
    Order,
    OrderedProduct,
    Product,
    Product_cart,
    Receipt,
    User,
)


class CustomUserCreationForm(BaseUserCreationForm):
    """Creation form adapted to the custom User model (email login)."""

    class Meta:
        model = User
        fields = ("email", "name", "phone")


class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = User
        fields = "__all__"


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    form = CustomUserChangeForm
    add_form = CustomUserCreationForm

    list_display = ("email", "name", "phone", "is_staff", "is_verified")
    list_filter = ("is_staff", "is_superuser", "is_active", "is_verified")
    search_fields = ("email", "name", "phone")
    ordering = ("email",)

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal info", {"fields": ("name", "phone", "image", "username")}),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "is_verified",
                    "groups",
                    "user_permissions",
                ),
            },
        ),
        (
            "Important dates",
            {"fields": ("last_login", "date_joined", "created_at", "updated_at")},
        ),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "name", "phone", "password1", "password2"),
            },
        ),
    )


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "category",
        "price",
        "quantity",
        "defaultSize",
        "new_hit",
        "created_at",
    )
    list_filter = ("category", "defaultSize", "new_hit")
    search_fields = ("name", "category__name")
    list_select_related = ("category",)
    readonly_fields = ("created_at", "updated_at")


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("id", "user")
    search_fields = ("user__email", "user__name")
    list_select_related = ("user",)


@admin.register(Product_cart)
class ProductCartAdmin(admin.ModelAdmin):
    list_display = ("id", "product", "cart", "quantity", "size", "created_at")
    list_filter = ("size",)
    search_fields = ("product__name", "cart__user__email")
    list_select_related = ("product", "cart")
    readonly_fields = ("created_at",)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user_email",
        "status",
        "total_price",
        "created_at",
    )
    list_filter = ("status",)
    search_fields = ("user__email", "user__name")
    list_select_related = ("user",)
    readonly_fields = ("created_at", "updated_at")


@admin.register(OrderedProduct)
class OrderedProductAdmin(admin.ModelAdmin):
    list_display = ("id", "order", "product", "quantity", "price_at_purchase")
    search_fields = ("order__id", "product__name", "order__user__email")
    list_select_related = ("order", "product")


@admin.register(Receipt)
class ReceiptAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "flw_transaction_id",
        "order",
        "user",
        "amount_paid",
        "currency",
        "status",
        "created_at",
    )
    list_filter = ("status", "currency")
    search_fields = (
        "flw_transaction_id",
        "tx_ref",
        "order__id",
        "user__email",
    )
    list_select_related = ("order", "user")
    readonly_fields = ("created_at",)
