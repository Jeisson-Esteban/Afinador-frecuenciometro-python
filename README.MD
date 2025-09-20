# Afinador Universal con Python

 Afinador Universal construida con Python, Tkinter, NumPy y PyAudio. Esta herramienta captura audio en tiempo real desde un micrófono, detecta la frecuencia fundamental de las notas tocadas y proporciona una retroalimentación visual precisa para ayudar a afinar cualquier instrumento musical.

![Captura de pantalla del Afinador](images/afinador_universal.png)

## 🎸 Características

-   **Detección de Tono en Tiempo Real:** Analiza el audio del micrófono para encontrar la frecuencia principal.
-   **Visualización de Nota y Frecuencia:** Muestra la nota musical más cercana (ej. `La4`, `Do#5`) y su frecuencia en Hz.
-   **Indicador Visual de Afinación:** Una aguja sobre una escala indica si la nota está bemol (baja), sostenido (alta) o perfectamente afinada.
-   **Feedback por Color:** La nota y la aguja cambian de color para una retroalimentación instantánea:
    -   **Verde:** Perfectamente afinado.
    -   **Amarillo:** Ligeramente desafinado.
    -   **Rojo:** Desafinado.
-   **Visualizador de Onda:** Un pequeño gráfico muestra la forma de la onda de audio capturada.
-   **Selector de Micrófono:** Permite al usuario elegir entre los dispositivos de entrada de audio disponibles en el sistema.
-   **Temas de Interfaz:** Incluye un tema claro y uno oscuro para adaptarse a las preferencias del usuario.

## 🎶 Teoría y Metodología detrás del Afinador

Reside en dos conceptos clave implementados en el código: la autocorrelación y la conversión de frecuencia a notas musicales.

### 1. Autocorrelación para la Detección de Frecuencia

Para determinar la frecuencia de una señal de audio (el tono de una nota), la aplicación utiliza el método de **autocorrelación**. Este proceso compara una señal de audio con una copia de sí misma, pero ligeramente retrasada en el tiempo. El objetivo es encontrar el retraso en el que la señal se parece más a sí misma. Este retraso corresponde al **periodo** de la onda de audio.

La función `detect_pitch_autocorr` en el código realiza este cálculo. El pico más alto en el resultado de la autocorrelación (excluyendo el pico inicial en el retraso cero) nos da el periodo. Una vez que se conoce el periodo, la frecuencia se calcula con la siguiente ecuación:

$$
Frecuencia\ (Hz) = \frac{Tasa\ de\ Muestreo\ (Hz)}{Periodo\ (muestras)}
$$

![formula de frecuencia](images/frecuencia.png)

En el código, esto se traduce como `rate / peak`. Este método es robusto y eficaz para encontrar la frecuencia fundamental de una nota musical.

### 2. Conversión a Notas y Cents

Una vez que se detecta la frecuencia, el afinador la convierte a una nota musical conocida (como `La`, `Do#`, etc.) y calcula qué tan precisa está. Esto se logra usando la fórmula estándar para convertir la frecuencia de una nota a su número MIDI:

$$
n_{midi} = 12 \cdot \log_2\left(\frac{f_{actual}}{440}\right) + 69
$$

![Conversión a Notas](images/conversion_notas.png)

donde *f_actual* es la frecuencia detectada. Esta ecuación te da el número de la nota MIDI más cercana.

Luego, para medir la desviación, el afinador calcula la diferencia en **cents**. Un cent es la centésima parte de un semitono, lo que permite una medición muy precisa de la afinación. La fórmula utilizada para los cents es:

$$
cents = 1200 \cdot \log_2\left(\frac{f_{actual}}{f_{ideal}}\right)
$$

![Conversión a Notas y Cents](images/conversion_cents.png)

donde *f_ideal* es la frecuencia perfecta de la nota detectada. Este valor de `cents` es lo que se usa para mover la aguja en la interfaz y cambiar los colores, dándote una retroalimentación visual clara.

### 3. Visualización de la Onda (Frecuenciómetro)

El frecuenciómetro en la parte inferior de la aplicación muestra una representación visual de la onda de sonido capturada en tiempo real. Este gráfico, también conocido como **oscilograma**, traza la amplitud (volumen) de la señal a lo largo del tiempo.

Para una nota musical, verás una forma de onda periódica y repetitiva. La rapidez con la que se repite este patrón determina la **frecuencia** (el tono), mientras que la forma específica de la onda define el **timbre** o "color" del sonido, que es lo que diferencia a un violín de una guitarra tocando la misma nota.

![frecuenciometro](images/frecuenciometro.png)

!Ejemplo de Onda
*(Nota: Reemplaza esta imagen por una captura del frecuenciómetro de tu app)*

## 💻 Análisis del Código: Funciones Clave

Para entender mejor cómo la teoría se traduce en código, aquí hay un desglose de las dos funciones más importantes del afinador.

### Detección de Frecuencia: `detect_pitch_autocorr`

Esta función es el corazón del motor de detección. Recibe un fragmento de audio (`data`) y la tasa de muestreo (`rate`) y devuelve la frecuencia fundamental.

```python
def detect_pitch_autocorr(self, data, rate):
    # ...
```

Los pasos que sigue son:
1.  **Eliminar el Componente DC:** `data = data - np.mean(data)` elimina cualquier desplazamiento de la onda de su eje central, lo que mejora la precisión de la autocorrelación.
2.  **Calcular la Autocorrelación:** `corr = np.correlate(data, data, mode="full")` realiza la operación matemática principal, generando una nueva señal que muestra qué tan similar es el audio a sí mismo en diferentes desfases.
3.  **Encontrar el Pico Relevante:** El código busca el pico más alto en la señal de autocorrelación. La posición (`peak`) de este pico corresponde al **periodo** de la onda de sonido original.
4.  **Calcular la Frecuencia:** Finalmente, aplica la fórmula `rate / peak` para convertir el periodo (en muestras) a una frecuencia (en Hercios).

### Conversión a Nota: `freq_to_note_with_cents`

Una vez que tenemos una frecuencia, esta función la traduce a un formato musicalmente útil.

```python
def freq_to_note_with_cents(self, freq):
    # ...
```

Su lógica es la siguiente:
1.  **Convertir a Número MIDI:** Usa la fórmula `n_midi = 12 * np.log2(freq / 440.0) + 69` para convertir la frecuencia en un valor numérico en la escala MIDI, donde `La4` (440 Hz) es la nota 69.
2.  **Encontrar la Nota Ideal:** Redondea `n_midi` al entero más cercano para identificar la nota musical más próxima. Luego, calcula la frecuencia "perfecta" (`note_freq`) para esa nota.
3.  **Calcular la Desviación (Cents):** Compara la frecuencia original (`freq`) con la frecuencia ideal (`note_freq`) usando la fórmula de cents: `cents = 1200 * np.log2(freq / note_freq)`. Este valor indica qué tan "desafinado" está el sonido (positivo es agudo, negativo es grave).
4.  **Determinar Nombre y Octava:** Convierte el número MIDI en un nombre de nota (ej. "Sol#") y un número de octava para mostrarlo en la interfaz.

## �️ Requisitos

Para ejecutar esta aplicación, necesitarás tener instalado lo siguiente:

-   Python 3.x
-   `numpy`
-   `pyaudio`

`Tkinter` también es necesario, pero generalmente viene incluido en las instalaciones estándar de Python.

## ⚙️ Instalación

1.  **Clona o descarga el repositorio:**
    ```bash
    git clone https://github.com/tu-usuario/tu-repositorio.git
    cd tu-repositorio
    ```

2.  **(Opcional pero recomendado) Crea un entorno virtual:**
    ```bash
    # En macOS/Linux
    python3 -m venv venv
    source venv/bin/activate

    # En Windows
    python -m venv venv
    venv\Scripts\activate
    ```

3.  **Instala las dependencias:**
    ```bash
    pip install numpy pyaudio
    ```
    > **Nota sobre PyAudio:** La instalación de `pyaudio` puede requerir dependencias adicionales.
    > -   **En Windows:** `pip install pyaudio` suele ser suficiente.
    > -   **En macOS:** `brew install portaudio` y luego `pip install pyaudio`.
    > -   **En Debian/Ubuntu:** `sudo apt-get install portaudio19-dev python3-pyaudio` o `pip install pyaudio`.

## ▶️ Uso

Una vez que las dependencias estén instaladas, ejecuta el script principal desde tu terminal:

```bash
python afinador.py
```

Al iniciar la aplicación:
1.  Selecciona el micrófono que deseas usar desde el menú desplegable.
2.  Haz clic en el botón "Usar este micrófono".
3.  Toca una nota en tu instrumento. La interfaz se actualizará en tiempo real para mostrarte qué tan afinado estás.
