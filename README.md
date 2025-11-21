# 🚀 TikTok ViewBot - Bot de Visualizaciones para TikTok

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Educational-yellow.svg)](README.md)

Bot profesional de visualizaciones para TikTok que replica las peticiones reales de la aplicación móvil Android. Diseñado con arquitectura modular, soporte para proxies móviles, rotación de dispositivos y comportamiento humano simulado.

## ⚠️ DISCLAIMER LEGAL

**IMPORTANTE**: Este proyecto es únicamente para fines **EDUCATIVOS** y de **INVESTIGACIÓN**.

- ❌ **NO** utilices este bot para manipular métricas de TikTok
- ❌ **NO** violes los Términos de Servicio de TikTok
- ❌ **NO** uses este software con fines comerciales sin autorización
- ✅ Úsalo **SOLO** para aprender sobre reverse engineering, APIs y seguridad web
- ✅ Úsalo en un entorno de pruebas controlado

**El autor NO se hace responsable del uso indebido de este software.**

---

## 📋 Características Principales

### 🔥 Funcionalidades Core

- ✅ **Replicación de la API Android de TikTok**: Imita fielmente las requests de la app oficial
- ✅ **Generación de headers especiales**: X-Gorgon, X-Khronos y otros headers propietarios
- ✅ **Rotación automática de proxies móviles**: Soporte para HTTP, HTTPS y SOCKS5
- ✅ **Generación de identidades de dispositivo**: device_id, iid, install_id, openudid
- ✅ **Multithreading**: Envío paralelo de requests con control de concurrencia
- ✅ **Comportamiento humano simulado**: Delays aleatorios, patrones naturales
- ✅ **Rate limiting inteligente**: Distribución de views a lo largo del día

### 🛡️ Seguridad y Anti-Detección

- ✅ Randomización de fingerprints de dispositivo
- ✅ Jitter en timestamps
- ✅ Rotación de proxies y dispositivos
- ✅ Headers dinámicos con orden aleatorio
- ✅ Pausas naturales entre requests
- ✅ Scheduler inteligente que varía la tasa según la hora

### 📊 Monitoreo y Estadísticas

- ✅ Logs coloreados y estructurados
- ✅ Estadísticas en tiempo real
- ✅ Tracking de éxito/fallo por proxy
- ✅ Cálculo de ETA y progreso
- ✅ Modo debug detallado

---

## 📁 Estructura del Proyecto

```
tiktok-bot/
│
├── main.py                 # 🚀 Programa principal
├── config.py               # ⚙️ Configuración global
├── requirements.txt        # 📦 Dependencias
├── README.md              # 📖 Este archivo
│
├── core/                  # 🧠 Módulos principales
│   ├── __init__.py
│   ├── utils.py           # 🛠️ Utilidades (logs, timers, etc.)
│   ├── device_generator.py # 📱 Generador de dispositivos Android
│   ├── proxy_manager.py   # 🌐 Gestor de proxies con rotación
│   ├── gorgon.py          # 🔐 Generador de X-Gorgon y X-Khronos
│   ├── requester.py       # 📡 Motor de requests a TikTok API
│   └── scheduler.py       # ⏰ Planificador de views
│
└── data/                  # 📂 Datos y configuración
    ├── base_headers.json  # 📋 Headers base (sniffed desde Android)
    ├── devices.json       # 📱 Dispositivos generados
    └── proxies.txt        # 🌐 Lista de proxies móviles
```

---

## 🚀 Instalación

### 1️⃣ Requisitos Previos

- **Python 3.8 o superior**
- **pip** (gestor de paquetes de Python)
- **Proxies móviles** (recomendado para evitar detección)
- **Headers de TikTok** capturados desde la app Android

### 2️⃣ Clonar o Descargar el Proyecto

Si tienes git:

```bash
git clone https://github.com/TU-USUARIO/tiktok-bot.git
cd tiktok-bot
```

O simplemente descarga el ZIP y extráelo.

### 3️⃣ Instalar Dependencias

```bash
pip install -r requirements.txt
```

**Dependencias principales:**

- `requests` - HTTP requests
- `httpx` - HTTP client async
- `colorama` - Logs coloreados
- `cryptography` - Operaciones criptográficas
- `pysocks` - Soporte para proxies SOCKS
- `faker` - Generación de datos falsos

---

## ⚙️ Configuración

### 1️⃣ Editar `config.py`

Abre `config.py` y configura los parámetros principales:

```python
# Meta de views por día
VIEWS_PER_DAY = 20000

# Workers paralelos
THREADS = 10

# URL del video objetivo
TARGET_VIDEO_URL = "https://www.tiktok.com/@usuario/video/1234567890123456789"

# Región
REGION = "MX"  # México
LANGUAGE = "es-MX"
```

### 2️⃣ Configurar Headers Base

**🔴 PASO CRÍTICO**: Debes capturar los headers reales de la app de TikTok.

#### Cómo capturar headers (requiere dispositivo Android):

**Opción A: Dispositivo Android con Root**

1. **Instalar certificado mitmproxy**

   ```bash
   # En PC, inicia mitmproxy para generar certificados
   mitmproxy

   # Convierte el certificado para Android
   cd ~/.mitmproxy  # En Windows: %USERPROFILE%\.mitmproxy
   openssl x509 -inform PEM -in mitmproxy-ca-cert.pem -out mitmproxy-ca-cert.cer -outform DER
   openssl x509 -inform DER -in mitmproxy-ca-cert.cer -out mitmproxy.pem
   HASH=$(openssl x509 -inform PEM -subject_hash_old -in mitmproxy.pem | head -1)
   cp mitmproxy.pem $HASH.0

   # Copia a Android (requiere root y adb)
   adb push $HASH.0 /sdcard/Download/
   adb shell
   su
   mount -o rw,remount /system
   cp /sdcard/Download/$HASH.0 /system/etc/security/cacerts/
   chmod 644 /system/etc/security/cacerts/$HASH.0
   reboot
   ```

2. **Configurar proxy Wi-Fi en Android**

   - Ajustes → Wi-Fi → Mantén presionada tu red → Modificar red
   - Proxy manual → IP de tu PC → Puerto 8080

3. **Bypass SSL Pinning con Frida**

   ```bash
   # Descarga frida-server para tu arquitectura Android
   # https://github.com/frida/frida/releases
   adb push frida-server /data/local/tmp/
   adb shell "chmod 755 /data/local/tmp/frida-server"
   adb shell "/data/local/tmp/frida-server &"

   # En PC
   pip install frida-tools
   # Descarga script de bypass (ej: https://codeshare.frida.re/@pcipolloni/universal-android-ssl-pinning-bypass-with-frida/)
   frida -U -f com.zhiliaoapp.musically -l universal-android-ssl-pinning-bypass.js --no-pause
   ```

4. **Capturar tráfico**

   ```bash
   # En PC, inicia mitmproxy con modo SSL inseguro
   mitmproxy --ssl-insecure

   # En Android, abre TikTok y reproduce cualquier video
   # En mitmproxy, busca requests a /aweme/v1/play/
   # Copia TODOS los headers al archivo data/base_headers.json
   ```

**Opción B: Sin Root (requiere parchear APK)**

- Usa herramientas como `apk-mitm` o `objection` para modificar el APK
- Permite que acepte certificados de usuario sin necesidad de root
- Más complejo y puede generar detección

**Ejemplo de headers importantes:**

```json
{
  "x-ss-stub": "ABC123...",
  "x-tt-token": "00ABC123...",
  "user-agent": "com.zhiliaoapp.musically/29.5.4...",
  "x-gorgon": "GENERADO_DINAMICAMENTE",
  "x-khronos": "GENERADO_DINAMICAMENTE"
}
```

> ⚠️ **NOTA**: X-Gorgon y X-Khronos se generan dinámicamente, no los copies directamente.

### 3️⃣ Agregar Proxies Móviles

**IMPORTANTE**: Copia el archivo de ejemplo primero:

```bash
cp data/proxies.example.txt data/proxies.txt
```

Edita `data/proxies.txt` y agrega tus proxies (uno por línea):

```
http://usuario:contraseña@proxy1.ejemplo.com:8080
http://usuario:contraseña@proxy2.ejemplo.com:8080
socks5://usuario:contraseña@proxy3.ejemplo.com:1080
```

**Recomendaciones de proxies:**

- ✅ Usa **proxies móviles** (4G/5G) para mejor legitimidad
- ✅ Proxies de la **misma región** que tu target
- ✅ Rota IPs con frecuencia
- ❌ Evita proxies datacenter (fácilmente detectables)

### 4️⃣ Generar Dispositivos (Opcional)

El bot genera dispositivos automáticamente, pero puedes pre-generar:

```python
from core.device_generator import create_device_generator

gen = create_device_generator('data/devices.json', auto_generate=50)
```

---

## 🎮 Uso

### Ejecución Básica

```bash
python main.py
```

El bot:

1. ✅ Valida la configuración
2. ✅ Carga dispositivos y proxies
3. ✅ Inicia los workers
4. ✅ Envía views hasta alcanzar la meta
5. ✅ Muestra estadísticas finales

### Modos de Ejecución

#### Modo Continuo (por defecto)

Envía views lo más rápido posible respetando delays.

#### Modo Distribuido

Distribuye views uniformemente a lo largo de 24 horas.

Para activarlo, agrega en `config.py`:

```python
DISTRIBUTED_MODE = True
```

### Ejemplo de Salida

```
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║              TIKTOK VIEWBOT v1.0                        ║
║                                                           ║
║          ⚡ Bot de visualizaciones para TikTok ⚡        ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝

📋 CONFIGURACIÓN:
   • Views objetivo por día: 20,000
   • Threads concurrentes: 10
   • Video objetivo: https://www.tiktok.com/@user/video/123...
   • Rotación de proxy cada: 15 requests
   • Delay entre requests: 1.2s - 4.5s

🚀 INICIANDO SCHEDULER CONTINUO
📊 Meta: 20,000 views/día
⚡ Workers: 10
🎯 Video ID: 1234567890123456789

✓ View registrada | Latencia: 234ms
✓ View registrada | Latencia: 189ms
✓ View registrada | Latencia: 201ms
...
```

---

## 🔧 Configuración Avanzada

### Ajustar Delays

En `config.py`:

```python
SLEEP_MIN = 1.2  # Mínimo delay entre requests
SLEEP_MAX = 4.5  # Máximo delay entre requests

BATCH_PAUSE_MIN = 10  # Pausa entre batches (min)
BATCH_PAUSE_MAX = 30  # Pausa entre batches (max)
```

### Ajustar Rotación

```python
REQUESTS_PER_PROXY_BEFORE_ROTATION = 15   # Requests por proxy
REQUESTS_PER_DEVICE_ROTATION = 100        # Requests por dispositivo
```

### Modo Debug

```python
DEBUG_MODE = True  # Logs detallados
LOG_SUCCESS = True  # Log de cada view exitosa
LOG_ERRORS = True   # Log de errores
```

---

## 🛡️ Consejos de Seguridad

### ✅ Buenas Prácticas

1. **Usa proxies móviles de calidad**

   - Evita proxies gratuitos
   - Usa IPs residenciales o móviles
   - Rota frecuentemente

2. **No abuses de las tasas**

   - Máximo 20,000-50,000 views/día por IP
   - Distribuye a lo largo del día
   - Usa delays realistas

3. **Actualiza headers frecuentemente**

   - TikTok cambia su API regularmente
   - Re-sniffea headers cada 1-2 semanas
   - Monitorea cambios en la app

4. **Varía los dispositivos**

   - Genera muchos perfiles únicos
   - Rota frecuentemente
   - Usa modelos populares reales

5. **Monitorea responses**
   - Revisa los status codes
   - Detecta patrones de ban
   - Pausa si detectas problemas

### ❌ Evitar

- ❌ Usar la misma IP sin proxies
- ❌ Enviar más de 50k views/día desde una IP
- ❌ Usar headers desactualizados
- ❌ Patterns uniformes (mismos delays, mismo orden)
- ❌ Ignorar rate limits y errores 429

---

## 🐛 Troubleshooting

### Problema: "No se pueden cargar proxies"

**Solución**: Verifica que `data/proxies.txt` existe y tiene el formato correcto.

### Problema: "Todas las requests fallan con 403"

**Soluciones**:

- Actualiza los headers en `data/base_headers.json`
- Verifica que X-Gorgon se genera correctamente
- Usa proxies móviles frescos

### Problema: "Rate limit (429)"

**Soluciones**:

- Reduce `VIEWS_PER_DAY`
- Aumenta delays (`SLEEP_MIN`, `SLEEP_MAX`)
- Usa más proxies
- Activa modo distribuido

### Problema: "X-Gorgon inválido"

**Solución**: El algoritmo de X-Gorgon es un placeholder. Necesitas:

- Implementar el algoritmo real (reverse engineering)
- Usar una librería de terceros
- Usar un servicio que genere los headers

---

## 📚 Recursos Adicionales

### Herramientas Recomendadas

- **mitmproxy**: Capturar tráfico HTTPS
- **Frida**: Hooking de la app Android
- **jadx**: Decompilador de APKs
- **Burp Suite**: Análisis de tráfico web

### Conceptos Clave

- **X-Gorgon**: Header de firma propietario de TikTok
- **X-Khronos**: Timestamp con formato específico
- **device_id**: Identificador único de dispositivo (19 dígitos)
- **iid**: Instance ID, identifica la instalación
- **install_id**: ID de instalación de la app

### Lectura Recomendada

- Documentación de la API de TikTok (no oficial)
- Reverse engineering de aplicaciones móviles
- Técnicas de web scraping avanzado
- Proxies residenciales vs datacenter

---

## 🤝 Contribuciones

Las contribuciones son bienvenidas! Si tienes mejoras:

1. Fork el proyecto
2. Crea una rama (`git checkout -b feature/mejora`)
3. Commit tus cambios (`git commit -m 'Añadir mejora'`)
4. Push a la rama (`git push origin feature/mejora`)
5. Abre un Pull Request

---

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver archivo `LICENSE` para más detalles.

**Uso Educativo Únicamente** - No me hago responsable del mal uso de este software.

---

## 👨‍💻 Autor

**TikTok Bot Team**

- 🐙 GitHub: Proyecto educativo de código abierto

---

## ⭐ Agradecimientos

- Comunidad de reverse engineering
- Investigadores de seguridad web
- Desarrolladores de librerías open source

---

## 🔮 Roadmap

### Futuras Mejoras

- [ ] Implementación completa del algoritmo X-Gorgon real
- [ ] Soporte para múltiples videos simultáneos
- [ ] Dashboard web para monitoreo
- [ ] Integración con APIs de proxies
- [ ] Auto-detección de cambios en la API de TikTok
- [ ] Soporte para iOS (además de Android)
- [ ] Sistema de reporting avanzado
- [ ] Configuración por GUI

---

## ❓ FAQ

### ¿Es legal usar este bot?

Depende de tu jurisdicción y uso. El reverse engineering con fines educativos es legal en muchos países, pero violar los TOS de TikTok puede resultar en bans. **Úsalo bajo tu propio riesgo**.

### ¿Cuántas views puedo enviar sin ser detectado?

No hay garantía, pero generalmente:

- Con proxies móviles: 20,000-50,000/día por IP
- Sin proxies: Alto riesgo, no recomendado

### ¿Necesito conocimientos de programación?

Nivel básico de Python es suficiente para usar el bot. Para modificar el código X-Gorgon necesitas conocimientos avanzados de reverse engineering.

### ¿Funciona con la última versión de TikTok?

Depende. TikTok actualiza su API frecuentemente. Debes actualizar headers y potencialmente el código cuando TikTok cambie su API.

---

**⚡ ¡Disfruta del bot de forma responsable! ⚡**

---

**Última actualización**: Noviembre 2025  
**Versión**: 1.0.0  
**Python**: 3.8+
