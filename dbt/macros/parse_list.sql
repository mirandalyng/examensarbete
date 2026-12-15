{# --- List Parsing Macros --- #}
{% macro parse_list(col) -%}
{# Parses a stringified list (e.g. "['pop', 'rock']") into a clean DuckDB list of non-empty strings. #}
list_filter(
    list_transform(
        string_split(regexp_replace({{ col }}, '^\[|\]$', '', 'g'), ', '),
        x -> trim(x, chr(39) || chr(34))
    ),
    x -> x <> ''
)
{%- endmacro %}