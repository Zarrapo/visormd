# Sintaxis Markdown

Cada elemento muestra cómo se escribe y, debajo, cómo se ve en VisorMD.

## Títulos

```markdown
# Título
## Apartado
### Subapartado
```

Forman el índice de la izquierda.

## Texto

```markdown
**negrita**, *cursiva*, ~~tachado~~ y `código`
```

**negrita**, *cursiva*, ~~tachado~~ y `código`

## Párrafos y saltos de línea

```markdown
Primera línea\
Segunda línea

Otro párrafo
```

Primera línea\
Segunda línea

Otro párrafo

## Listas

```markdown
- Elemento
  - Elemento anidado
- Otro elemento
```

- Elemento
  - Elemento anidado
- Otro elemento

```markdown
1. Primero
2. Segundo
```

1. Primero
2. Segundo

## Tareas

```markdown
- [x] Hecha
- [ ] Pendiente
```

- [x] Hecha
- [ ] Pendiente

## Enlaces

```markdown
[Wikipedia](https://es.wikipedia.org)

https://es.wikipedia.org
```

[Wikipedia](https://es.wikipedia.org)

https://es.wikipedia.org

```markdown
[Otro documento](notas.md)
[Un apartado](#listas)
```

Un documento vecino y un apartado del propio documento, con el título en minúsculas y con guiones.

## Imágenes

```markdown
![Descripción](imagenes/foto.jpg)
```

La ruta es relativa a la carpeta del documento.

## Citas y alertas

```markdown
> Texto citado
```

> Texto citado

```markdown
> [!NOTE]
> Información complementaria.
```

> [!NOTE]
> Información complementaria.

```markdown
> [!WARNING]
> Un riesgo.
```

> [!WARNING]
> Un riesgo.

También existen `[!TIP]`, `[!IMPORTANT]` y `[!CAUTION]`.

## Código

````markdown
```sh
ls -l
```
````

```sh
ls -l
```

## Tablas

```markdown
| Orden | Función |
| :--- | ---: |
| `ls` | Lista |
```

| Orden | Función |
| :--- | ---: |
| `ls` | Lista |

Los dos puntos fijan la alineación de la columna.

## Línea divisoria

```markdown
---
```

---

## Notas al pie

```markdown
Texto con una nota[^1].

[^1]: Contenido de la nota.
```

La nota aparece al final del documento.

Texto con una nota[^1].

[^1]: Contenido de la nota.

## Caracteres literales

```markdown
\*sin cursiva\*
```

\*sin cursiva\*

