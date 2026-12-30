//! Sólo bucles sobre datos ya leídos por filex.verificador.
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::PyByteArray;

fn paeth(a: u8, b: u8, c: u8) -> u8 {
    let ac = i16::from(a) - i16::from(c);
    let bc = i16::from(b) - i16::from(c);
    let pc = (ac + bc).abs();
    if bc.abs() <= ac.abs() && bc.abs() <= pc {
        a
    } else if ac.abs() <= pc {
        b
    } else {
        c
    }
}

#[pyfunction]
fn png<'py>(
    py: Python<'py>,
    filtro: u8,
    fila: &[u8],
    previo: &[u8],
) -> PyResult<Bound<'py, PyByteArray>> {
    if previo.len() != fila.len() || !(1..=4).contains(&filtro) {
        return Err(PyValueError::new_err("carril PNG inválido"));
    }
    PyByteArray::new_with(py, fila.len(), |out| {
        let (mut a, mut c) = (0u8, 0u8);
        for (i, &b) in previo.iter().enumerate() {
            let pred = match filtro {
                1 => a,
                2 => b,
                3 => u8::midpoint(a, b),
                _ => paeth(a, b, c),
            };
            a = fila[i].wrapping_add(pred);
            out[i] = a;
            c = b;
        }
        Ok(())
    })
}

#[pyfunction]
fn alph<'py>(
    py: Python<'py>,
    plano: &[u8],
    ancho: usize,
    filtro: u8,
) -> PyResult<Bound<'py, PyByteArray>> {
    if ancho == 0 || !(1..=3).contains(&filtro) {
        return Err(PyValueError::new_err("plano ALPH inválido"));
    }
    PyByteArray::new_with(py, plano.len(), |out| {
        for (i, &residuo) in plano.iter().enumerate() {
            let pred = if i == 0 {
                0
            } else if i < ancho {
                out[i - 1]
            } else if i % ancho == 0 || filtro == 2 {
                out[i - ancho]
            } else if filtro == 1 {
                out[i - 1]
            } else {
                let d = i16::from(out[i - 1]) + i16::from(out[i - ancho])
                    - i16::from(out[i - ancho - 1]);
                d.clamp(0, 255) as u8
            };
            out[i] = residuo.wrapping_add(pred);
        }
        Ok(())
    })
}

// Misma semántica que _BitsLSB. Al consultar Huffman se permite mirar
// ceros más allá del final, pero nunca consumirlos.
type Tabla = (Vec<(u16, u16)>, u8);
struct Bits<'a> {
    datos: &'a [u8],
    pos: usize,
    acc: u32,
    n: u8,
}

impl Bits<'_> {
    fn ojear(&mut self, k: u8) -> usize {
        while self.n < k && self.pos < self.datos.len() {
            self.acc |= u32::from(self.datos[self.pos]) << self.n;
            self.pos += 1;
            self.n += 8;
        }
        (self.acc & ((1 << k) - 1)) as usize
    }

    fn saltar(&mut self, k: u8) -> PyResult<()> {
        if k > self.n {
            return Err(PyValueError::new_err("flujo VP8L truncado"));
        }
        self.acc >>= k;
        self.n -= k;
        Ok(())
    }

    fn simbolo(&mut self, (tabla, bits): &Tabla) -> PyResult<usize> {
        let (sim, largo) = tabla[self.ojear(*bits)];
        if largo > u16::from(*bits) {
            return Err(PyValueError::new_err("codigo Huffman invalido"));
        }
        self.saltar(largo as u8)?;
        Ok(sim as usize)
    }

    fn prefijo(&mut self, sim: usize) -> PyResult<usize> {
        if sim < 4 {
            return Ok(sim + 1);
        }
        if sim >= 40 {
            return Err(PyValueError::new_err("codigo Huffman invalido"));
        }
        let extra = ((sim - 2) >> 1) as u8;
        let bajo = self.ojear(extra);
        self.saltar(extra)?;
        Ok(((2 + (sim & 1)) << extra) + bajo + 1)
    }
}

/// Flujo de un solo grupo, sin caché ni transformaciones. Escribimos el
/// resultado directamente en el bytearray de CPython, sin lienzo intermedio.
#[pyfunction]
fn vp8l<'py>(
    py: Python<'py>,
    datos: &[u8],
    estado: (usize, u32, u8),
    dimensiones: (usize, usize),
    plano_alfa: bool,
    tablas: [Tabla; 5],
    planos: [(i8, i8); 120],
) -> PyResult<Bound<'py, PyByteArray>> {
    let (pos, acc, n) = estado;
    let (ancho, alto) = dimensiones;
    if n > 24
        || ancho == 0
        || alto == 0
        || ancho.saturating_mul(alto) > 65536
        || tablas.iter().any(|(t, b)| *b > 15 || t.len() != 1 << b)
    {
        return Err(PyValueError::new_err("parámetros VP8L inválidos"));
    }
    let mut br = Bits { datos, pos, acc, n };
    let paso = if plano_alfa { 1 } else { 4 };
    PyByteArray::new_with(py, ancho * alto * paso, |out| {
        let mut i = 0;
        while i < out.len() {
            let cod = br.simbolo(&tablas[0])?;
            if cod < 256 {
                let r = br.simbolo(&tablas[1])? as u8;
                let b = br.simbolo(&tablas[2])? as u8;
                let a = br.simbolo(&tablas[3])? as u8;
                if plano_alfa {
                    out[i] = cod as u8;
                } else {
                    out[i..i + 4].copy_from_slice(&[r, cod as u8, b, a]);
                }
                i += paso;
            } else {
                let lon = br.prefijo(cod - 256)? * paso;
                let sim = br.simbolo(&tablas[4])?;
                let codigo = br.prefijo(sim)?;
                let dist = if codigo > 120 {
                    codigo - 120
                } else {
                    let (dx, dy) = planos[codigo - 1];
                    (dy as isize * ancho as isize + dx as isize).max(1) as usize
                } * paso;
                if dist > i || i + lon > out.len() {
                    return Err(PyValueError::new_err(
                        "referencia hacia atras fuera de rango",
                    ));
                }
                // Las referencias pueden solaparse, incluso con distancia 1.
                for _ in 0..lon {
                    out[i] = out[i - dist];
                    i += 1;
                }
            }
        }
        Ok(())
    })
}

#[pymodule]
mod filex_r4 {
    #[pymodule_export]
    use super::{alph, png, vp8l};
    use pyo3::prelude::*;
    #[pyfunction]
    fn vacio() {}
}
