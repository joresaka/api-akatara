-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Sep 09, 2025 at 01:56 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `forcasting_app`
--

-- --------------------------------------------------------

--
-- Table structure for table `admins`
--

CREATE TABLE `admins` (
  `id` int(11) NOT NULL,
  `username` varchar(255) NOT NULL,
  `password` varchar(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `admins`
--

INSERT INTO `admins` (`id`, `username`, `password`) VALUES
(1, 'admin', 'admin123');

-- --------------------------------------------------------

--
-- Table structure for table `barang`
--

CREATE TABLE `barang` (
  `kode` varchar(255) NOT NULL,
  `nama` varchar(255) NOT NULL,
  `kategori` varchar(255) NOT NULL,
  `harga` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `barang`
--

INSERT INTO `barang` (`kode`, `nama`, `kategori`, `harga`) VALUES
('ak2', 'Americano', 'Minuman', 15000),
('tea1', 'Berry Tea', 'Minuman', 15000),
('tea11', 'Basic Tea', 'Minuman', 6000);

-- --------------------------------------------------------

--
-- Table structure for table `penjualan`
--

CREATE TABLE `penjualan` (
  `id` int(11) NOT NULL,
  `tanggal` date NOT NULL,
  `kode_barang` varchar(255) NOT NULL,
  `nama_barang` varchar(255) NOT NULL,
  `jumlah` int(11) NOT NULL,
  `total` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `penjualan`
--

INSERT INTO `penjualan` (`id`, `tanggal`, `kode_barang`, `nama_barang`, `jumlah`, `total`) VALUES
(3, '2024-01-10', 'ak2', 'Americano', 31, 465000),
(4, '2024-01-11', 'ak2', 'Americano', 57, 855000),
(5, '2024-01-12', 'ak2', 'Americano', 78, 1170000),
(6, '2024-01-13', 'ak2', 'Americano', 66, 990000),
(7, '2024-01-14', 'ak2', 'Americano', 95, 1425000),
(8, '2024-01-15', 'ak2', 'Americano', 87, 1305000),
(9, '2024-01-16', 'ak2', 'Americano', 71, 1065000),
(10, '2024-01-17', 'ak2', 'Americano', 83, 1245000),
(11, '2024-01-18', 'ak2', 'Americano', 115, 1725000),
(12, '2024-01-19', 'ak2', 'Americano', 115, 1725000),
(13, '2024-01-20', 'ak2', 'Americano', 127, 1905000),
(14, '2024-01-21', 'ak2', 'Americano', 148, 2220000),
(15, '2024-01-10', 'tea11', 'Basic Tea', 31, 186000),
(16, '2024-01-11', 'tea11', 'Basic Tea', 57, 342000),
(17, '2024-01-12', 'tea11', 'Basic Tea', 78, 468000),
(18, '2024-01-13', 'tea11', 'Basic Tea', 66, 396000),
(19, '2024-01-14', 'tea11', 'Basic Tea', 95, 570000),
(20, '2024-01-15', 'tea11', 'Basic Tea', 87, 522000),
(21, '2024-01-16', 'tea11', 'Basic Tea', 71, 426000),
(22, '2024-01-17', 'tea11', 'Basic Tea', 83, 498000),
(23, '2024-01-18', 'tea11', 'Basic Tea', 115, 690000),
(24, '2024-01-19', 'tea11', 'Basic Tea', 115, 690000),
(25, '2024-01-20', 'tea11', 'Basic Tea', 127, 762000),
(26, '2024-01-21', 'tea11', 'Basic Tea', 148, 888000);

--
-- Indexes for dumped tables
--

--
-- Indexes for table `admins`
--
ALTER TABLE `admins`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`);

--
-- Indexes for table `barang`
--
ALTER TABLE `barang`
  ADD PRIMARY KEY (`kode`);

--
-- Indexes for table `penjualan`
--
ALTER TABLE `penjualan`
  ADD PRIMARY KEY (`id`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `admins`
--
ALTER TABLE `admins`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `penjualan`
--
ALTER TABLE `penjualan`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=27;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
