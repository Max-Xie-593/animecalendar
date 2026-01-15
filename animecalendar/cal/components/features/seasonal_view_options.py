from django_components import component, register

@register("seasonal_view_options")
class SeasonalViewOptions(component.Component):
    template_name = "features/html_templates/seasonal_view_options.html"

    def get_context_data(self, current_year=2026, is_winter=False, is_spring=False, is_summer=False, is_fall=False):
        # Generate years from current year down to 1950
        # Ensure current_year is treated as int for range generation, though it might come in as string from template
        try:
            current_year_int = int(current_year)
        except (ValueError, TypeError):
             current_year_int = 2026

        # We want the max year to be at least 2026, or the current year if it's later
        # The original JS used new Date().getFullYear(). Let's approximate that behavior or just use the passed in current_year as the pivot if it's reasonable.
        # Actually, the original JS logic was: start at current real-time year, go down to 1950.
        # And requestedYear was selected.
        
        import datetime
        real_current_year = datetime.date.today().year
        # Fix max year to at least 2026 as per user requirement in previous convo? 
        # The JS said: let year = currentYear; ... min="1950" max="2026" in input.
        # But wait, the JS loop was `for (let year = currentYear; year >= 1950; year--)`. 
        # And `currentYear` was `new Date().getFullYear()`.
        
        years = range(real_current_year, 1949, -1)
        
        return {
            "current_year": current_year_int,
            "years": years,
            "is_winter": is_winter,
            "is_spring": is_spring,
            "is_summer": is_summer,
            "is_fall": is_fall,
        }
