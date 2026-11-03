workspace "CitaSalud Arequipa 2.0" "Arquitectura guiada por atributos de calidad para la red de 40 centros de salud." {

    model {
        paciente = person "Paciente" "Ciudadano que consulta cupos y reserva citas médicas en la red de salud."
        personalSalud = person "Personal de Salud" "Médicos y enfermeros que atienden citas y registran atenciones."
        administrador = person "Administrador Red de Salud" "Gestiona establecimientos, médicos y configuraciones."

        reniec = softwareSystem "Servicio de Identidad (RENIEC / MINSA)" "Servicio externo de consulta y validación de DNI." "External"
        pasarelaPago = softwareSystem "Pasarela de Pago (Yape / Plin / Tarjeta)" "Servicio externo de cobros digitales de consultas." "External"
        notificacionesExt = softwareSystem "Servicio Mensajería (WhatsApp / SMS)" "Servicio externo para envío de recordatorios de citas." "External"

        citaSalud = softwareSystem "CitaSalud Arequipa 2.0" "Plataforma integral de gestión de citas médicas de la red de salud." {
            pwaApp = container "PWA / Web App" "Interfaz de usuario responsiva para pacientes y personal de salud. [QA-03: Offline-first con IndexedDB]" "React / Service Worker"
            
            apiApp = container "API Monolito Modular" "Núcleo de lógica de negocio, validación y gestión de citas. [QA-01, QA-04: RLS y claims JWT]" "Python / Django REST Framework" {
                moduloCatalogo = component "Módulo de Catálogo de Turnos" "Consulta y filtrado de turnos médicos disponibles. [QA-01]"
                moduloReservas = component "Módulo de Reservas y Estados" "Gestión del ciclo de vida de la cita médica (Patrón State). [QA-01]"
                moduloResiliencia = component "Módulo de Resiliencia y Outbox" "Circuit Breaker y procesamiento diferido de validaciones. [QA-02]"
                moduloIdentidad = component "Módulo de Identidad y Seguridad" "Autenticación, roles y aislamiento multitenant. [QA-04, QA-06]"
            }

            cacheRedis = container "Caché de Turnos" "Almacenamiento temporal de cupos disponibles con TTL de 30 s. [QA-01]" "Redis 7 In-Memory"
            dbPostgres = container "Base de Datos Relacional" "Persistencia transaccional de citas, outbox, turnos e historias. [QA-01: Índices B-Tree, QA-02: Tabla Outbox, QA-04: RLS]" "PostgreSQL 16"
            workerAsincrono = container "Worker Asincrónico" "Procesa en diferido la tabla Outbox tras la recuperación de servicios externos. [QA-02]" "Python / Celery"
        }

        # Relaciones
        paciente -> pwaApp "Consulta disponibilidad y reserva citas [HTTPS]"
        personalSalud -> pwaApp "Gestiona turnos y atenciones médicas [HTTPS]"
        administrador -> pwaApp "Aprovisiona nuevos centros de salud en ≤ 2 h [QA-06]"

        pwaApp -> apiApp "Envía peticiones de reserva y consulta [JSON/HTTPS]"
        apiApp -> cacheRedis "Lee disponibilidad de turnos con TTL 30 s [QA-01]"
        apiApp -> dbPostgres "Lee y escribe con políticas RLS de aislamiento [QA-04]"
        apiApp -> moduloResiliencia "Deriva validación de identidad ante fallas [QA-02]"
        moduloResiliencia -> reniec "Consulta DNI con Circuit Breaker y reintentos [QA-02]"
        moduloResiliencia -> dbPostgres "Guarda validaciones pendientes en tabla Outbox [QA-02]"
        workerAsincrono -> dbPostgres "Consume registros pendientes de Outbox [QA-02]"
        workerAsincrono -> reniec "Revalida DNI diferidos al recuperarse el proveedor [QA-02]"
        apiApp -> pasarelaPago "Procesa cobros desacoplados con Strategy y Adapter [QA-07]"
        apiApp -> notificacionesExt "Envía recordatorios asíncronos vía Observer"
    }

    views {
        systemContext citaSalud "Contexto" {
            include *
            autoLayout lr
        }

        container citaSalud "Contenedores" {
            include *
            autoLayout lr
        }

        styles {
            element "Person" {
                shape Person
                background #1A3A5C
                color #ffffff
            }
            element "Software System" {
                background #2E75B6
                color #ffffff
            }
            element "Container" {
                background #2E75B6
                color #ffffff
            }
            element "External" {
                background #8C8C8C
                color #ffffff
            }
            element "Database" {
                shape Cylinder
                background #1E7B34
                color #ffffff
            }
        }
    }
}
