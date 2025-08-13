#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Консольный Bluetooth Low Energy мессенджер
Использует библиотеку bleak для современной поддержки Bluetooth
"""

import asyncio
import threading
import time
from datetime import datetime
from bleak import BleakScanner, BleakClient, BleakServer
from bleak.backends.characteristic import BleakGATTCharacteristic

# UUID для нашего сервиса и характеристики
SERVICE_UUID = "12345678-1234-5678-9abc-123456789abc"
MESSAGE_CHAR_UUID = "87654321-4321-8765-cba9-cba987654321"

class BLEMessenger:
    def __init__(self):
        self.connected = False
        self.running = False
        self.client = None
        self.server = None
        self.message_characteristic = None
        self.received_messages = []
        
    async def scan_devices(self):
        """Поиск BLE устройств"""
        print("🔍 Поиск Bluetooth LE устройств...")
        try:
            devices = await BleakScanner.discover(timeout=10.0)
            if not devices:
                print("❌ Устройства не найдены")
                return []
            
            print(f"✅ Найдено {len(devices)} устройств:")
            for i, device in enumerate(devices, 1):
                name = device.name or "Неизвестное устройство"
                print(f"  {i}. {name} ({device.address})")
            
            return devices
        except Exception as e:
            print(f"❌ Ошибка поиска устройств: {e}")
            return []
    
    def notification_handler(self, sender: BleakGATTCharacteristic, data: bytearray):
        """Обработчик входящих сообщений"""
        try:
            message = data.decode('utf-8')
            timestamp = datetime.now().strftime("%H:%M:%S")
            print(f"\n📨 [{timestamp}] Собеседник: {message}")
            print("💬 Ваше сообщение: ", end="", flush=True)
        except Exception as e:
            print(f"❌ Ошибка обработки сообщения: {e}")
    
    async def connect_to_device(self, address):
        """Подключение к BLE устройству"""
        try:
            print(f"🔄 Подключение к {address}...")
            
            self.client = BleakClient(address)
            await self.client.connect()
            
            print(f"✅ Подключение к {address} установлено")
            
            # Подписка на уведомления
            await self.client.start_notify(MESSAGE_CHAR_UUID, self.notification_handler)
            
            self.connected = True
            self.running = True
            
            return True
            
        except Exception as e:
            print(f"❌ Ошибка подключения: {e}")
            return False
    
    async def send_message(self, message):
        """Отправка сообщения"""
        if not self.connected or not self.client:
            print("❌ Нет активного соединения")
            return False
        
        try:
            data = message.encode('utf-8')
            await self.client.write_gatt_char(MESSAGE_CHAR_UUID, data)
            return True
        except Exception as e:
            print(f"❌ Ошибка отправки сообщения: {e}")
            return False
    
    async def disconnect(self):
        """Отключение"""
        self.running = False
        self.connected = False
        
        if self.client and self.client.is_connected:
            try:
                await self.client.stop_notify(MESSAGE_CHAR_UUID)
                await self.client.disconnect()
            except:
                pass
        
        print("🔌 Соединение закрыто")
    
    async def chat_loop(self):
        """Основной цикл чата"""
        print("\n💬 Чат начат! Введите сообщения (или 'quit' для выхода)")
        print("=" * 50)
        
        try:
            while self.running and self.connected:
                # Используем asyncio для неблокирующего ввода
                message = await asyncio.get_event_loop().run_in_executor(
                    None, input, "💬 Ваше сообщение: "
                )
                
                if message.lower() in ['quit', 'exit', 'выход']:
                    break
                
                if message.strip():
                    if await self.send_message(message):
                        timestamp = datetime.now().strftime("%H:%M:%S")
                        print(f"✅ [{timestamp}] Отправлено")
                
        except KeyboardInterrupt:
            print("\n🛑 Прерывание пользователем")
        except Exception as e:
            print(f"❌ Ошибка в чате: {e}")
        
        await self.disconnect()

async def main():
    """Главная функция"""
    print("🔵 Bluetooth LE Мессенджер")
    print("=" * 30)
    
    messenger = BLEMessenger()
    
    try:
        while True:
            print("\nВыберите действие:")
            print("1. 🔍 Найти устройства и подключиться")
            print("2. ❌ Выход")
            
            choice = input("\nВаш выбор (1-2): ").strip()
            
            if choice == '1':
                devices = await messenger.scan_devices()
                if not devices:
                    continue
                
                try:
                    device_num = int(input("\nВведите номер устройства для подключения: ")) - 1
                    if 0 <= device_num < len(devices):
                        address = devices[device_num].address
                        if await messenger.connect_to_device(address):
                            await messenger.chat_loop()
                    else:
                        print("❌ Неверный номер устройства")
                except ValueError:
                    print("❌ Введите корректный номер")
                except KeyboardInterrupt:
                    print("\n🛑 Операция отменена")
            
            elif choice == '2':
                print("👋 До свидания!")
                break
            
            else:
                print("❌ Неверный выбор")
    
    except KeyboardInterrupt:
        print("\n🛑 Программа завершена")
    
    finally:
        await messenger.disconnect()

def run_messenger():
    """Запуск мессенджера"""
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Программа завершена")

if __name__ == "__main__":
    run_messenger()
