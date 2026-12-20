class AccessibleErrorMixin:
    """Expose bound field validation errors to assistive technology."""

    def full_clean(self):
        super().full_clean()
        if self._errors is None:
            return

        for field_name, errors in self._errors.items():
            field = self.fields.get(field_name)
            if field is None or not errors:
                continue
            bound_field = self[field_name]
            field.widget.attrs["aria-invalid"] = "true"
            field.widget.attrs["aria-describedby"] = f"{bound_field.id_for_label}-error"
