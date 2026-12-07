--
-- PostgreSQL database dump
--

\restrict tuhdEo8KdjIfNhVmNPJSnb9NRtF5NrgysIJQXZPsUVOsMdPe3GYKvo0BzhXJ1KK

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: anggota; Type: TABLE; Schema: public; Owner: abibul
--

CREATE TABLE public.anggota (
    id_anggota integer NOT NULL,
    nama_anggota text NOT NULL,
    umur_anggota smallint NOT NULL,
    sudah_menang boolean DEFAULT false NOT NULL,
    dibuat_pada timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT chk_nama_anggota CHECK ((nama_anggota ~ '\S'::text)),
    CONSTRAINT chk_umur_anggota CHECK ((umur_anggota > 0))
);


ALTER TABLE public.anggota OWNER TO abibul;

--
-- Name: anggota_id_anggota_seq; Type: SEQUENCE; Schema: public; Owner: abibul
--

ALTER TABLE public.anggota ALTER COLUMN id_anggota ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.anggota_id_anggota_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: arisan; Type: TABLE; Schema: public; Owner: abibul
--

CREATE TABLE public.arisan (
    id_arisan smallint DEFAULT 1 NOT NULL,
    nama_arisan text NOT NULL,
    iuran bigint NOT NULL,
    putaran_sekarang integer DEFAULT 1 NOT NULL,
    pengurus_id integer NOT NULL,
    dibuat_pada timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT chk_id CHECK ((id_arisan = 1)),
    CONSTRAINT chk_iuran CHECK ((iuran > 0)),
    CONSTRAINT chk_nama_arisan CHECK ((nama_arisan ~ '\S'::text)),
    CONSTRAINT chk_putaran_sekarang CHECK ((putaran_sekarang > 0))
);


ALTER TABLE public.arisan OWNER TO abibul;

--
-- Name: pencairan; Type: TABLE; Schema: public; Owner: abibul
--

CREATE TABLE public.pencairan (
    id_pencairan integer NOT NULL,
    id_anggota integer NOT NULL,
    jumlah bigint NOT NULL,
    putaran integer NOT NULL,
    tanggal date NOT NULL,
    CONSTRAINT chk_jumlah CHECK ((jumlah > 0)),
    CONSTRAINT chk_putaran CHECK ((putaran > 0))
);


ALTER TABLE public.pencairan OWNER TO abibul;

--
-- Name: pencairan_id_pencairan_seq; Type: SEQUENCE; Schema: public; Owner: abibul
--

ALTER TABLE public.pencairan ALTER COLUMN id_pencairan ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.pencairan_id_pencairan_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: pengguna; Type: TABLE; Schema: public; Owner: abibul
--

CREATE TABLE public.pengguna (
    id_pengguna integer NOT NULL,
    username text NOT NULL,
    password text NOT NULL,
    dibuat_pada timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT chk_username CHECK ((username ~ '\S'::text))
);


ALTER TABLE public.pengguna OWNER TO abibul;

--
-- Name: pengguna_id_pengguna_seq; Type: SEQUENCE; Schema: public; Owner: abibul
--

ALTER TABLE public.pengguna ALTER COLUMN id_pengguna ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.pengguna_id_pengguna_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: pengurus; Type: TABLE; Schema: public; Owner: abibul
--

CREATE TABLE public.pengurus (
    id integer NOT NULL,
    nama text NOT NULL,
    umur smallint NOT NULL,
    jabatan character varying(10) DEFAULT 'ketua'::character varying NOT NULL,
    CONSTRAINT chk_jabatan CHECK (((jabatan)::text ~ '\S'::text)),
    CONSTRAINT chk_nama CHECK ((nama ~ '\S'::text)),
    CONSTRAINT chk_umur CHECK ((umur > 0))
);


ALTER TABLE public.pengurus OWNER TO abibul;

--
-- Name: pengurus_id_seq; Type: SEQUENCE; Schema: public; Owner: abibul
--

ALTER TABLE public.pengurus ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.pengurus_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: setoran; Type: TABLE; Schema: public; Owner: abibul
--

CREATE TABLE public.setoran (
    id_setoran integer NOT NULL,
    id_anggota integer NOT NULL,
    jumlah bigint NOT NULL,
    putaran integer NOT NULL,
    tanggal date DEFAULT now() NOT NULL,
    CONSTRAINT chk_jumlah CHECK ((jumlah > 0)),
    CONSTRAINT chk_putaran CHECK ((putaran > 0))
);


ALTER TABLE public.setoran OWNER TO abibul;

--
-- Name: setoran_id_setoran_seq; Type: SEQUENCE; Schema: public; Owner: abibul
--

ALTER TABLE public.setoran ALTER COLUMN id_setoran ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.setoran_id_setoran_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Data for Name: anggota; Type: TABLE DATA; Schema: public; Owner: abibul
--

COPY public.anggota (id_anggota, nama_anggota, umur_anggota, sudah_menang, dibuat_pada) FROM stdin;
\.


--
-- Data for Name: arisan; Type: TABLE DATA; Schema: public; Owner: abibul
--

COPY public.arisan (id_arisan, nama_arisan, iuran, putaran_sekarang, pengurus_id, dibuat_pada) FROM stdin;
\.


--
-- Data for Name: pencairan; Type: TABLE DATA; Schema: public; Owner: abibul
--

COPY public.pencairan (id_pencairan, id_anggota, jumlah, putaran, tanggal) FROM stdin;
\.


--
-- Data for Name: pengguna; Type: TABLE DATA; Schema: public; Owner: abibul
--

COPY public.pengguna (id_pengguna, username, password, dibuat_pada) FROM stdin;
\.


--
-- Data for Name: pengurus; Type: TABLE DATA; Schema: public; Owner: abibul
--

COPY public.pengurus (id, nama, umur, jabatan) FROM stdin;
\.


--
-- Data for Name: setoran; Type: TABLE DATA; Schema: public; Owner: abibul
--

COPY public.setoran (id_setoran, id_anggota, jumlah, putaran, tanggal) FROM stdin;
\.


--
-- Name: anggota_id_anggota_seq; Type: SEQUENCE SET; Schema: public; Owner: abibul
--

SELECT pg_catalog.setval('public.anggota_id_anggota_seq', 1, false);


--
-- Name: pencairan_id_pencairan_seq; Type: SEQUENCE SET; Schema: public; Owner: abibul
--

SELECT pg_catalog.setval('public.pencairan_id_pencairan_seq', 1, false);


--
-- Name: pengguna_id_pengguna_seq; Type: SEQUENCE SET; Schema: public; Owner: abibul
--

SELECT pg_catalog.setval('public.pengguna_id_pengguna_seq', 1, false);


--
-- Name: pengurus_id_seq; Type: SEQUENCE SET; Schema: public; Owner: abibul
--

SELECT pg_catalog.setval('public.pengurus_id_seq', 1, false);


--
-- Name: setoran_id_setoran_seq; Type: SEQUENCE SET; Schema: public; Owner: abibul
--

SELECT pg_catalog.setval('public.setoran_id_setoran_seq', 1, false);


--
-- Name: anggota anggota_pkey; Type: CONSTRAINT; Schema: public; Owner: abibul
--

ALTER TABLE ONLY public.anggota
    ADD CONSTRAINT anggota_pkey PRIMARY KEY (id_anggota);


--
-- Name: arisan arisan_pkey; Type: CONSTRAINT; Schema: public; Owner: abibul
--

ALTER TABLE ONLY public.arisan
    ADD CONSTRAINT arisan_pkey PRIMARY KEY (id_arisan);


--
-- Name: pencairan pencairan_pkey; Type: CONSTRAINT; Schema: public; Owner: abibul
--

ALTER TABLE ONLY public.pencairan
    ADD CONSTRAINT pencairan_pkey PRIMARY KEY (id_pencairan);


--
-- Name: pengguna pengguna_pkey; Type: CONSTRAINT; Schema: public; Owner: abibul
--

ALTER TABLE ONLY public.pengguna
    ADD CONSTRAINT pengguna_pkey PRIMARY KEY (id_pengguna);


--
-- Name: pengurus pengurus_pkey; Type: CONSTRAINT; Schema: public; Owner: abibul
--

ALTER TABLE ONLY public.pengurus
    ADD CONSTRAINT pengurus_pkey PRIMARY KEY (id);


--
-- Name: setoran setoran_pkey; Type: CONSTRAINT; Schema: public; Owner: abibul
--

ALTER TABLE ONLY public.setoran
    ADD CONSTRAINT setoran_pkey PRIMARY KEY (id_setoran);


--
-- Name: unq_nama_anggota; Type: INDEX; Schema: public; Owner: abibul
--

CREATE UNIQUE INDEX unq_nama_anggota ON public.anggota USING btree (lower(nama_anggota));


--
-- Name: setoran fk_id_anggota; Type: FK CONSTRAINT; Schema: public; Owner: abibul
--

ALTER TABLE ONLY public.setoran
    ADD CONSTRAINT fk_id_anggota FOREIGN KEY (id_anggota) REFERENCES public.anggota(id_anggota);


--
-- Name: arisan fk_pengurus_id; Type: FK CONSTRAINT; Schema: public; Owner: abibul
--

ALTER TABLE ONLY public.arisan
    ADD CONSTRAINT fk_pengurus_id FOREIGN KEY (pengurus_id) REFERENCES public.pengurus(id) ON DELETE RESTRICT;


--
-- PostgreSQL database dump complete
--

\unrestrict tuhdEo8KdjIfNhVmNPJSnb9NRtF5NrgysIJQXZPsUVOsMdPe3GYKvo0BzhXJ1KK

