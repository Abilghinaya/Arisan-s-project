-- ============================================================
-- Skema database aplikasi web Kocokin (Kelompok PBO)
-- Target: PostgreSQL 14+ (diuji pada PostgreSQL 18)
--
-- File ini bersifat idempotent: aman dijalankan berulang kali.
-- Struktur mengikuti dump `arisan_database.sql`, dengan dua
-- perbaikan integritas:
--   1. foreign key pencairan -> anggota
--   2. unique index username pengguna (case-insensitive)
-- ============================================================

CREATE TABLE IF NOT EXISTS public.pengurus (
    id integer NOT NULL GENERATED ALWAYS AS IDENTITY,
    nama text NOT NULL,
    umur smallint NOT NULL,
    jabatan character varying(10) DEFAULT 'ketua'::character varying NOT NULL,
    CONSTRAINT pengurus_pkey PRIMARY KEY (id),
    CONSTRAINT chk_jabatan CHECK ((jabatan)::text ~ '\S'::text),
    CONSTRAINT chk_nama CHECK (nama ~ '\S'::text),
    CONSTRAINT chk_umur CHECK (umur > 0)
);

CREATE TABLE IF NOT EXISTS public.anggota (
    id_anggota integer NOT NULL GENERATED ALWAYS AS IDENTITY,
    nama_anggota text NOT NULL,
    umur_anggota smallint NOT NULL,
    sudah_menang boolean DEFAULT false NOT NULL,
    dibuat_pada timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT anggota_pkey PRIMARY KEY (id_anggota),
    CONSTRAINT chk_nama_anggota CHECK (nama_anggota ~ '\S'::text),
    CONSTRAINT chk_umur_anggota CHECK (umur_anggota > 0)
);

CREATE TABLE IF NOT EXISTS public.arisan (
    id_arisan smallint DEFAULT 1 NOT NULL,
    nama_arisan text NOT NULL,
    iuran bigint NOT NULL,
    putaran_sekarang integer DEFAULT 1 NOT NULL,
    pengurus_id integer NOT NULL,
    dibuat_pada timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT arisan_pkey PRIMARY KEY (id_arisan),
    CONSTRAINT chk_id CHECK (id_arisan = 1),
    CONSTRAINT chk_iuran CHECK (iuran > 0),
    CONSTRAINT chk_nama_arisan CHECK (nama_arisan ~ '\S'::text),
    CONSTRAINT chk_putaran_sekarang CHECK (putaran_sekarang > 0),
    CONSTRAINT fk_pengurus_id FOREIGN KEY (pengurus_id)
        REFERENCES public.pengurus(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS public.setoran (
    id_setoran integer NOT NULL GENERATED ALWAYS AS IDENTITY,
    id_anggota integer NOT NULL,
    jumlah bigint NOT NULL,
    putaran integer NOT NULL,
    tanggal date DEFAULT now() NOT NULL,
    CONSTRAINT setoran_pkey PRIMARY KEY (id_setoran),
    CONSTRAINT chk_jumlah CHECK (jumlah > 0),
    CONSTRAINT chk_putaran CHECK (putaran > 0),
    CONSTRAINT fk_id_anggota FOREIGN KEY (id_anggota)
        REFERENCES public.anggota(id_anggota)
);

CREATE TABLE IF NOT EXISTS public.pencairan (
    id_pencairan integer NOT NULL GENERATED ALWAYS AS IDENTITY,
    id_anggota integer NOT NULL,
    jumlah bigint NOT NULL,
    putaran integer NOT NULL,
    tanggal date NOT NULL,
    CONSTRAINT pencairan_pkey PRIMARY KEY (id_pencairan),
    CONSTRAINT chk_jumlah CHECK (jumlah > 0),
    CONSTRAINT chk_putaran CHECK (putaran > 0),
    CONSTRAINT fk_pencairan_anggota FOREIGN KEY (id_anggota)
        REFERENCES public.anggota(id_anggota)
);

CREATE TABLE IF NOT EXISTS public.pengguna (
    id_pengguna integer NOT NULL GENERATED ALWAYS AS IDENTITY,
    username text NOT NULL,
    password text NOT NULL,
    dibuat_pada timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT pengguna_pkey PRIMARY KEY (id_pengguna),
    CONSTRAINT chk_username CHECK (username ~ '\S'::text)
);

-- Nama anggota unik tanpa memperhatikan huruf besar/kecil.
CREATE UNIQUE INDEX IF NOT EXISTS unq_nama_anggota
    ON public.anggota USING btree (lower(nama_anggota));

-- Username login unik tanpa memperhatikan huruf besar/kecil.
CREATE UNIQUE INDEX IF NOT EXISTS unq_username_pengguna
    ON public.pengguna USING btree (lower(username));

-- Index bantu untuk laporan dan pengecekan riwayat.
CREATE INDEX IF NOT EXISTS idx_setoran_anggota
    ON public.setoran USING btree (id_anggota);
CREATE INDEX IF NOT EXISTS idx_pencairan_anggota
    ON public.pencairan USING btree (id_anggota);

-- Untuk database lama hasil import dump, tambahkan FK pencairan
-- apabila constraint tersebut belum ada.
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint
        WHERE conname = 'fk_pencairan_anggota'
          AND conrelid = 'public.pencairan'::regclass
    ) THEN
        ALTER TABLE public.pencairan
            ADD CONSTRAINT fk_pencairan_anggota
            FOREIGN KEY (id_anggota) REFERENCES public.anggota(id_anggota);
    END IF;
END $$;
