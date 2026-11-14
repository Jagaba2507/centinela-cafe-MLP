---
citekey: {{citekey}}
año: {{date | format("YYYY")}}
doi: {{DOI}}
---
# {{title}}

**Autores:** {{authors}}  
**Enlace:** {% if DOI %}https://doi.org/{{DOI}}{% else %}{{url}}{% endif %}  
**Abrir en Zotero:** {{desktopURI}}

## Por qué la usamos
{% persist "por-que" %}{% endpersist %}

## Dónde se cita en el proyecto
{% persist "donde" %}{% endpersist %}

## Ideas y citas textuales (con página)
{% persist "ideas" %}{% endpersist %}

## Anotaciones del PDF (se actualizan desde Zotero)
{% for annotation in annotations %}
> {{annotation.annotatedText}}{% if annotation.page %} (p. {{annotation.page}}){% endif %}
{% if annotation.comment %}
{{annotation.comment}}
{% endif %}
{% endfor %}

Volver a [[Referencias]]
