-- Base de datos del Gestor de Tareas (MySQL 8)
CREATE DATABASE IF NOT EXISTS gestor_tareas
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE gestor_tareas;

CREATE TABLE IF NOT EXISTS tareas (
  id            INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  titulo        VARCHAR(120)  NOT NULL,
  descripcion   VARCHAR(1000) NULL,
  estado        ENUM('pendiente', 'en_progreso', 'completada') NOT NULL DEFAULT 'pendiente',
  prioridad     ENUM('baja', 'media', 'alta') NOT NULL DEFAULT 'media',
  fecha_limite  DATE NULL,
  creada_en     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  actualizada_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_estado (estado),
  INDEX idx_prioridad (prioridad)
) ENGINE=InnoDB;

-- Datos de ejemplo
INSERT INTO tareas (titulo, descripcion, estado, prioridad, fecha_limite) VALUES
  ('Preparar defensa del proyecto de título', 'Revisar presentación y ensayar demo.', 'en_progreso', 'alta', CURRENT_DATE + INTERVAL 3 DAY),
  ('Actualizar CV y LinkedIn', 'Agregar proyectos y enlaces a GitHub.', 'completada', 'media', NULL),
  ('Repasar consultas SQL con JOIN', 'Ejercicios de práctica para entrevistas técnicas.', 'pendiente', 'media', CURRENT_DATE + INTERVAL 14 DAY),
  ('Postular a prácticas de desarrollo', 'Revisar ofertas en LinkedIn y GetOnBoard.', 'pendiente', 'alta', CURRENT_DATE + INTERVAL 7 DAY);
