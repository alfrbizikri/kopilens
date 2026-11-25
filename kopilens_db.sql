-- phpMyAdmin SQL Dump
-- version 6.0.0-dev+20261024.6eba7ba9ad
-- https://www.phpmyadmin.net/
--
-- Host: localhost:3306
-- Generation Time: Nov 25, 2026 at 02:36 AM
-- Server version: 8.4.3
-- PHP Version: 8.5.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `kopilens_db`
--

-- --------------------------------------------------------

--
-- Table structure for table `riwayat_analisis`
--
CREATE TABLE `riwayat_analisis` (
  `id` bigint UNSIGNED NOT NULL,
  `nama_file` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `tanggal_analisis` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `lebar_gambar` int DEFAULT NULL,
  `tinggi_gambar` int DEFAULT NULL,
  `kategori_prediksi` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `skor_kemiripan` decimal(8,2) DEFAULT NULL,
  `skor_green` decimal(8,2) DEFAULT NULL,
  `skor_light` decimal(8,2) DEFAULT NULL,
  `skor_medium` decimal(8,2) DEFAULT NULL,
  `skor_dark` decimal(8,2) DEFAULT NULL,
  `nilai_r` decimal(10,2) DEFAULT NULL,
  `nilai_g` decimal(10,2) DEFAULT NULL,
  `nilai_b` decimal(10,2) DEFAULT NULL,
  `nilai_h` decimal(10,2) DEFAULT NULL,
  `nilai_s` decimal(10,2) DEFAULT NULL,
  `nilai_v` decimal(10,2) DEFAULT NULL,
  `total_piksel` bigint DEFAULT NULL,
  `piksel_objek` bigint DEFAULT NULL,
  `piksel_latar` bigint DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `riwayat_analisis`
--

INSERT INTO `riwayat_analisis` (`id`, `nama_file`, `tanggal_analisis`, `lebar_gambar`, `tinggi_gambar`, `kategori_prediksi`, `skor_kemiripan`, `skor_green`, `skor_light`, `skor_medium`, `skor_dark`, `nilai_r`, `nilai_g`, `nilai_b`, `nilai_h`, `nilai_s`, `nilai_v`, `total_piksel`, `piksel_objek`, `piksel_latar`) VALUES
(1, 'dark_4.png', '2026-11-24 07:39:27', 224, 224, 'Dark', 75.97, 30.27, 26.60, 54.78, 75.97, 67.91, 58.59, 49.26, 14.82, 79.72, 67.91, 50176, 15731, 34445),
(2, 'green_1.png', '2026-11-24 09:11:36', 224, 224, 'Green', 75.00, 75.00, 37.17, 31.80, 32.41, 124.91, 118.16, 77.19, 25.90, 103.55, 124.91, 50176, 11928, 38248),
(3, 'green_1.png', '2026-11-24 09:15:47', 224, 224, 'Green', 75.00, 75.00, 37.17, 31.80, 32.41, 124.91, 118.16, 77.19, 25.90, 103.55, 124.91, 50176, 11928, 38248),
(4, 'green_1.png', '2026-11-24 09:15:51', 224, 224, 'Green', 75.00, 75.00, 37.17, 31.80, 32.41, 124.91, 118.16, 77.19, 25.90, 103.55, 124.91, 50176, 11928, 38248),
(5, 'green_1.png', '2026-11-24 09:17:40', 224, 224, 'Green', 75.00, 75.00, 37.17, 31.80, 32.41, 124.91, 118.16, 77.19, 25.90, 103.55, 124.91, 50176, 11928, 38248),
(6, 'green_1.png', '2026-11-24 09:18:55', 224, 224, 'Green', 75.00, 75.00, 37.17, 31.80, 32.41, 124.91, 118.16, 77.19, 25.90, 103.55, 124.91, 50176, 11928, 38248),
(7, 'green_1.png', '2026-11-24 09:22:19', 224, 224, 'Green', 75.00, 75.00, 37.17, 31.80, 32.41, 124.91, 118.16, 77.19, 25.90, 103.55, 124.91, 50176, 11928, 38248),
(8, 'green_1.png', '2026-11-24 09:24:27', 224, 224, 'Green', 75.00, 75.00, 37.17, 31.80, 32.41, 124.91, 118.16, 77.19, 25.90, 103.55, 124.91, 50176, 11928, 38248),
(9, 'green_1.png', '2026-11-24 09:25:12', 224, 224, 'Green', 75.00, 75.00, 37.17, 31.80, 32.41, 124.91, 118.16, 77.19, 25.90, 103.55, 124.91, 50176, 11928, 38248),
(10, 'green_1.png', '2026-11-24 09:37:45', 224, 224, 'Green', 75.00, 75.00, 37.17, 31.80, 32.41, 124.91, 118.16, 77.19, 25.90, 103.55, 124.91, 50176, 11928, 38248),
(11, 'dark_14.png', '2026-11-24 09:47:32', 224, 224, 'Dark', 75.25, 42.90, 30.84, 62.48, 75.25, 73.03, 57.76, 43.54, 14.33, 105.02, 73.04, 50176, 18005, 32171),
(12, 'green_3.png', '2026-11-24 09:47:42', 224, 224, 'Green', 65.61, 65.61, 35.25, 26.66, 27.35, 136.65, 129.60, 83.37, 26.17, 104.15, 136.65, 50176, 9507, 40669),
(13, 'green_3.png', '2026-11-24 10:32:12', 224, 224, 'Green', 65.61, 65.61, 35.25, 26.66, 27.35, 136.65, 129.60, 83.37, 26.17, 104.15, 136.65, 50176, 9507, 40669),
(14, 'videoframe_2575.png', '2026-11-24 15:05:24', 546, 312, 'Dark', 51.25, 37.02, 37.81, 48.70, 51.25, 101.94, 73.46, 61.10, 9.14, 128.60, 101.94, 170352, 23174, 147178),
(15, 'light_1.png', '2026-11-24 15:13:29', 224, 224, 'Light', 82.59, 42.87, 82.59, 49.58, 28.70, 128.31, 98.39, 43.85, 19.36, 173.59, 128.31, 50176, 10415, 39761),
(16, 'p7b.jpg', '2026-11-24 15:14:24', 1300, 1222, 'Dark', 6.36, 5.29, 4.58, 5.13, 6.36, 246.79, 246.87, 246.25, 101.24, 7.48, 249.86, 1588600, 953017, 635583),
(17, 'green_1.png', '2026-11-24 15:51:36', 224, 224, 'Green', 75.00, 75.00, 37.17, 31.80, 32.41, 124.91, 118.16, 77.19, 25.90, 103.55, 124.91, 50176, 11928, 38248),
(18, 'kopi1.png', '2026-11-25 02:30:07', 224, 224, 'Dark', 79.07, 41.53, 32.31, 65.55, 79.07, 68.42, 56.42, 43.33, 14.74, 104.44, 68.43, 50176, 14218, 35958);

--
-- Indexes for dumped tables
--

--
-- Indexes for table `riwayat_analisis`
--
ALTER TABLE `riwayat_analisis`
  ADD PRIMARY KEY (`id`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `riwayat_analisis`
--
ALTER TABLE `riwayat_analisis`
  MODIFY `id` bigint UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=19;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
