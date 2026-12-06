from django.contrib import admin

from .models import LGA, State, Ward


class LGAInline(admin.TabularInline):
    model = LGA
    fields = ("code", "name", "latitude", "longitude")
    extra = 0
    show_change_link = True


@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "capital", "zone", "lga_count")
    list_filter = ("zone",)
    search_fields = ("name", "capital")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [LGAInline]

    @admin.display(description="LGAs")
    def lga_count(self, obj):
        return obj.lgas.count()


@admin.register(LGA)
class LGAAdmin(admin.ModelAdmin):
    list_display = ("name", "state", "code", "ward_count")
    list_filter = ("state__zone", "state")
    search_fields = ("name", "state__name")
    list_select_related = ("state",)
    prepopulated_fields = {"slug": ("name",)}

    @admin.display(description="Wards")
    def ward_count(self, obj):
        return obj.wards.count()


@admin.register(Ward)
class WardAdmin(admin.ModelAdmin):
    list_display = ("name", "lga", "code")
    list_filter = ("lga__state",)
    search_fields = ("name", "lga__name", "lga__state__name")
    list_select_related = ("lga", "lga__state")
    autocomplete_fields = ("lga",)
