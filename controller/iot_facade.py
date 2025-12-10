# Цей файл є "кур'єром" (Фасадом), який фізично надсилає HTTP-запити  на адреси мікросервісів, 
# щоб отримати їхній статус або віддати їм команду.
import requests # Імпортуємо 'requests' для надсилання HTTP-запитів (це наш "кур'єр")
import logging # Імпортуємо 'logging' для запису інформації в консоль
from typing import Dict, List, Any
from devices.base_device import Device

logger = logging.getLogger(__name__) # Налаштовує логгер для цього файлу

class IOTFacade:
    """
    Патерн "Фасад". Його мета - приховати складну роботу зі спілкування з мікросервісами за простими методами (наприклад, get_device_status).
    """
    def __init__(self):
        self.devices: Dict[str, Device] = {} # Словник для зберігання зареєстрованих пристроїв
        self.client = requests.Session() # Створює 'сесію' requests. Це дозволяє повторно використовувати одне й те саме з'єднання

    def register_device(self, device: Device) -> str:
        """Реєструє пристрій у Фасаді"""
        self.devices[device.device_id] = device
        logger.info(f"Пристрій {device.device_id} зареєстровано на {device.base_url}")  # Виводимо в консоль інформацію про реєстрацію
        return device.device_id

    def get_device_status(self, device_id: str) -> Dict[str, Any]:
        """Отримує статус конкретного пристрою."""
        # 1. Знаходимо пристрій у словнику за його ID
        device = self.devices.get(device_id)
        if not device:
            return {"error": "Device not found"}
        try:
            # 2. Робимо  HTTP GET-запит на адресу мікросервісу  timeout=5 - чекати на відповідь не більше 5 секунд
            response = self.client.get(f"{device.base_url}/status", timeout=5)
            # 3. Перевіряємо, чи відповідь успішна.
            response.raise_for_status() 
            return response.json()
        
        except requests.RequestError as e:
            logger.error(f"Помилка запиту до {device_id}: {e}")
            return {"device_id": device_id, "type": "unknown", "connection": "error"}

    def get_all_status(self) -> List[Dict[str, Any]]:
        """Отримує статус всіх зареєстрованих пристроїв."""
        statuses = []
        for device_id in self.devices: # проходимо циклом по всіх ID пристроїв, які зареєстрували
            #і для кожного викликаємо метод get_device_status
            status = self.get_device_status(device_id)
            statuses.append(status)
        return statuses

    def perform_device_action(self, device_id: str, action: str, **kwargs) -> bool:
        """Виконує дію на пристрої."""

        device = self.devices.get(device_id) # 1. Знаходимо пристрій
        if not device:
            return False

        url = f"{device.base_url}" # 2. Починає будувати URL, на який надсилати POST-запит
        
        # 3. Додає до URL частину, що відповідає за дію
        # 'action' - це рядок ("power", "set_volume" тощо)
        # 'kwargs' - це словник з параметрами (state="on", level=80 тощо)
        if action == "power":  
            url += f"/power/{kwargs.get('state')}" # Буде: http://.../power/on
        elif action == "set_volume":    
            url += f"/volume/{kwargs.get('level')}" # Буде: http://.../volume/80
        elif action == "set_brightness":   
            url += f"/brightness/{kwargs.get('level')}" # Буде: http://.../brightness/50
        elif action == "position": # Для штор
            url += f"/position/{kwargs.get('value')}" # Буде: http://.../position/75
        else:
            logger.warning(f"Невідома дія '{action}' для {device_id}")
            return False

        try:
            # 4. Надсилаємо HTTP POST-запит на збудований URL
            response = self.client.post(url, timeout=5)
            response.raise_for_status() # Знову перевіряємо на помилки
            
            # 5. Повертає True, якщо мікросервіс відповів {"status": "success"}
            return response.json().get("status") == "success"
        except requests.RequestError as e:
            logger.error(f"Помилка виконання дії {action} на {device_id}: {e}")
            return False