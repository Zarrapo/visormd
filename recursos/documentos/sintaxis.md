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

## Definiciones

```markdown
Término
: Su definición
: Otra definición
```

Término
: Su definición
: Otra definición

GitHub no admite estas listas.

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

Una imagen de una carpeta, con la ruta relativa a la del documento:

```markdown
![Modo oscuro](../imagenes/Sintaxis.png)
```

![Modo oscuro](../imagenes/Sintaxis.png)

Una imagen de internet, que se descarga al abrir el documento:

```markdown
![Captura Ayuda](https://md.ordiales.ovh/images/markdown/VisorMD/Ayuda_Sintaxis_01.png)
```

![Captura Ayuda](https://md.ordiales.ovh/images/markdown/VisorMD/Ayuda_Sintaxis_01.png)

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

