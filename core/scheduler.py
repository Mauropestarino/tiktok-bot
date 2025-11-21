"""
Scheduler - Planificador de Views
==================================
Distribuye las views de forma natural a lo largo del día
Maneja threading, rate limiting y comportamiento humano
"""

import threading
import time
from queue import Queue
from typing import List, Callable, Optional
from datetime import datetime, timedelta

from core.utils import (
    log_info, log_error, log_warning, log_debug,
    batch_pause, format_number
)
from core.requester import TikTokRequester
import config


class ViewScheduler:
    """
    Planificador que distribuye views de forma natural
    Gestiona workers paralelos y rate limiting
    """
    
    def __init__(
        self,
        requester: TikTokRequester,
        views_per_day: int,
        num_workers: int
    ):
        """
        Inicializa el scheduler
        
        Args:
            requester: Instancia del requester
            views_per_day: Meta de views por día
            num_workers: Número de workers paralelos
        """
        self.requester = requester
        self.views_per_day = views_per_day
        self.num_workers = num_workers
        
        # Cola de trabajo
        self.task_queue: Queue = Queue()
        
        # Workers
        self.workers: List[threading.Thread] = []
        self.running = False
        
        # Estadísticas
        self.views_sent_today = 0
        self.start_time = None
        self.lock = threading.Lock()
    
    def _calculate_views_per_hour(self) -> int:
        """Calcula cuántas views enviar por hora"""
        return max(1, self.views_per_day // 24)
    
    def _calculate_delay_between_views(self) -> float:
        """Calcula el delay promedio entre views"""
        views_per_hour = self._calculate_views_per_hour()
        return 3600.0 / views_per_hour if views_per_hour > 0 else 60.0
    
    def _worker(self, worker_id: int, video_id: str) -> None:
        """
        Worker que procesa views desde la cola
        
        Args:
            worker_id: ID del worker
            video_id: ID del video objetivo
        """
        log_debug(f"Worker {worker_id} iniciado")
        
        while self.running:
            try:
                # Obtener tarea de la cola (con timeout para poder terminar)
                try:
                    task = self.task_queue.get(timeout=1)
                except:
                    continue
                
                # Enviar view
                success, message = self.requester.send_view(video_id)
                
                # Actualizar contador
                if success:
                    with self.lock:
                        self.views_sent_today += 1
                
                # Marcar tarea como completada
                self.task_queue.task_done()
                
                # Pequeña pausa entre requests del mismo worker
                time.sleep(config.SLEEP_MIN)
            
            except Exception as e:
                log_error(f"Error en worker {worker_id}: {e}")
        
        log_debug(f"Worker {worker_id} terminado")
    
    def start_workers(self, video_id: str) -> None:
        """
        Inicia los workers
        
        Args:
            video_id: ID del video objetivo
        """
        log_info(f"Iniciando {self.num_workers} workers...")
        
        self.running = True
        self.workers = []
        
        for i in range(self.num_workers):
            worker = threading.Thread(
                target=self._worker,
                args=(i, video_id),
                daemon=True
            )
            worker.start()
            self.workers.append(worker)
        
        log_info(f"✓ {self.num_workers} workers activos")
    
    def stop_workers(self) -> None:
        """Detiene todos los workers"""
        log_info("Deteniendo workers...")
        self.running = False
        
        # Esperar a que terminen
        for worker in self.workers:
            worker.join(timeout=5)
        
        log_info("✓ Workers detenidos")
    
    def add_tasks(self, count: int) -> None:
        """
        Agrega tareas a la cola
        
        Args:
            count: Número de views a agregar
        """
        for _ in range(count):
            self.task_queue.put(1)  # El valor no importa, solo cuenta
        
        log_debug(f"Agregadas {count} tareas a la cola")
    
    def run_continuous(self, video_id: str) -> None:
        """
        Ejecuta el scheduler continuamente hasta alcanzar la meta
        
        Args:
            video_id: ID del video objetivo
        """
        log_info(f"\n🚀 INICIANDO SCHEDULER CONTINUO")
        log_info(f"📊 Meta: {format_number(self.views_per_day)} views/día")
        log_info(f"⚡ Workers: {self.num_workers}")
        log_info(f"🎯 Video ID: {video_id}\n")
        
        self.start_time = datetime.now()
        self.views_sent_today = 0
        
        # Iniciar workers
        self.start_workers(video_id)
        
        try:
            while self.views_sent_today < self.views_per_day:
                # Calcular cuántas views agregar en este batch
                remaining = self.views_per_day - self.views_sent_today
                batch_size = min(config.BATCH_SIZE, remaining)
                
                # Agregar tareas
                self.add_tasks(batch_size)
                
                # Esperar a que se procesen
                log_info(f"Procesando batch de {batch_size} views...")
                self.task_queue.join()
                
                # Mostrar progreso
                self._print_progress()
                
                # Pausa entre batches
                if self.views_sent_today < self.views_per_day:
                    batch_pause()
        
        except KeyboardInterrupt:
            log_warning("\n⚠ Interrumpido por el usuario")
        
        finally:
            # Detener workers
            self.stop_workers()
            
            # Estadísticas finales
            self._print_final_stats()
    
    def run_distributed(self, video_id: str, hours: int = 24) -> None:
        """
        Ejecuta el scheduler distribuyendo views uniformemente
        
        Args:
            video_id: ID del video
            hours: Horas durante las cuales distribuir las views
        """
        log_info(f"\n🚀 INICIANDO SCHEDULER DISTRIBUIDO")
        log_info(f"📊 Meta: {format_number(self.views_per_day)} views en {hours}h")
        log_info(f"⚡ Workers: {self.num_workers}\n")
        
        self.start_time = datetime.now()
        self.views_sent_today = 0
        
        # Calcular views por hora
        views_per_hour = self.views_per_day // hours
        delay_between_batches = 3600.0 / (views_per_hour // config.BATCH_SIZE)
        
        log_info(f"📈 Enviando ~{views_per_hour} views/hora")
        log_info(f"⏱ Delay entre batches: {delay_between_batches:.1f}s\n")
        
        # Iniciar workers
        self.start_workers(video_id)
        
        try:
            batches_sent = 0
            
            while self.views_sent_today < self.views_per_day:
                batch_start = time.time()
                
                # Calcular tamaño del batch
                remaining = self.views_per_day - self.views_sent_today
                batch_size = min(config.BATCH_SIZE, remaining)
                
                # Enviar batch
                self.add_tasks(batch_size)
                self.task_queue.join()
                
                batches_sent += 1
                
                # Mostrar progreso
                if batches_sent % 5 == 0:
                    self._print_progress()
                
                # Esperar hasta el próximo batch
                if self.views_sent_today < self.views_per_day:
                    elapsed = time.time() - batch_start
                    sleep_time = max(0, delay_between_batches - elapsed)
                    
                    if sleep_time > 0:
                        log_debug(f"Esperando {sleep_time:.1f}s hasta próximo batch...")
                        time.sleep(sleep_time)
        
        except KeyboardInterrupt:
            log_warning("\n⚠ Interrumpido por el usuario")
        
        finally:
            self.stop_workers()
            self._print_final_stats()
    
    def _print_progress(self) -> None:
        """Imprime el progreso actual"""
        elapsed = datetime.now() - self.start_time
        progress = (self.views_sent_today / self.views_per_day) * 100
        
        # Calcular ETA
        if self.views_sent_today > 0:
            views_per_second = self.views_sent_today / elapsed.total_seconds()
            remaining_views = self.views_per_day - self.views_sent_today
            eta_seconds = remaining_views / views_per_second if views_per_second > 0 else 0
            eta = timedelta(seconds=int(eta_seconds))
        else:
            eta = timedelta(0)
        
        log_info(f"\n📊 PROGRESO: {self.views_sent_today}/{self.views_per_day} "
                f"({progress:.1f}%)")
        log_info(f"⏱ Tiempo transcurrido: {elapsed}")
        log_info(f"🕐 ETA: {eta}\n")
    
    def _print_final_stats(self) -> None:
        """Imprime estadísticas finales"""
        total_time = datetime.now() - self.start_time
        
        log_info("\n" + "="*60)
        log_info("📊 ESTADÍSTICAS FINALES")
        log_info("="*60)
        log_info(f"✓ Views enviadas: {format_number(self.views_sent_today)}")
        log_info(f"🎯 Meta: {format_number(self.views_per_day)}")
        log_info(f"📈 Progreso: {(self.views_sent_today/self.views_per_day*100):.1f}%")
        log_info(f"⏱ Tiempo total: {total_time}")
        
        if total_time.total_seconds() > 0:
            rate = self.views_sent_today / total_time.total_seconds() * 3600
            log_info(f"⚡ Tasa promedio: {rate:.1f} views/hora")
        
        log_info("="*60 + "\n")
        
        # Estadísticas del requester
        self.requester.print_stats()


class SmartScheduler(ViewScheduler):
    """
    Scheduler inteligente que ajusta la tasa según la hora del día
    Simula patrones de uso humano más realistas
    """
    
    # Multiplicadores por hora (0-23)
    # Menos actividad en madrugada, más en tarde/noche
    HOURLY_MULTIPLIERS = {
        0: 0.3, 1: 0.2, 2: 0.2, 3: 0.2, 4: 0.3, 5: 0.4,
        6: 0.6, 7: 0.8, 8: 1.0, 9: 1.2, 10: 1.3, 11: 1.4,
        12: 1.5, 13: 1.4, 14: 1.3, 15: 1.4, 16: 1.5, 17: 1.6,
        18: 1.7, 19: 1.8, 20: 1.9, 21: 1.8, 22: 1.5, 23: 0.8
    }
    
    def get_current_multiplier(self) -> float:
        """Obtiene el multiplicador para la hora actual"""
        current_hour = datetime.now().hour
        return self.HOURLY_MULTIPLIERS.get(current_hour, 1.0)
    
    def calculate_smart_batch_size(self) -> int:
        """Calcula el tamaño del batch basado en la hora"""
        base_batch = config.BATCH_SIZE
        multiplier = self.get_current_multiplier()
        return max(1, int(base_batch * multiplier))


# ============================================================================
# FUNCIONES DE CONVENIENCIA
# ============================================================================

def create_scheduler(
    requester: TikTokRequester,
    views_per_day: Optional[int] = None,
    num_workers: Optional[int] = None,
    smart: bool = False
) -> ViewScheduler:
    """
    Crea un scheduler
    
    Args:
        requester: Instancia del requester
        views_per_day: Meta de views (None = usar config)
        num_workers: Número de workers (None = usar config)
        smart: Si True, usa SmartScheduler
    
    Returns:
        Instancia del scheduler
    """
    views = views_per_day or config.VIEWS_PER_DAY
    workers = num_workers or config.THREADS
    
    if smart:
        return SmartScheduler(requester, views, workers)
    return ViewScheduler(requester, views, workers)
