//! Benchmark only. The Python harness owns the empty working directory,
//! time limit, write census, verification and publication.
use std::env;
use std::fs::File;
use std::io::{self, Read};
use std::path::Path;
use std::process::Command;
use std::time::Instant;

fn header(mut input: impl Read) -> io::Result<()> {
    let mut buf = [0; 24];
    input.read_exact(&mut buf)?;
    if &buf[..16] != b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR"
        || buf[16..20] == [0; 4]
        || buf[20..24] == [0; 4]
    {
        return Err(io::Error::new(io::ErrorKind::InvalidData, "invalid PNG"));
    }
    Ok(())
}

fn main() -> io::Result<()> {
    let args: Vec<_> = env::args_os().skip(1).collect();
    let [engine, source] = args.as_slice() else {
        return Err(io::Error::other("expected ImageMagick and a PNG fixture"));
    };
    let src = Path::new(source);
    if !src.is_absolute()
        || src.extension().is_none_or(|e| e != "png")
        || !Path::new(engine).is_absolute()
        || std::fs::read_dir(".")?.next().is_some()
    {
        return Err(io::Error::other(
            "expected absolute paths and an empty workspace",
        ));
    }
    let start = Instant::now();
    header(File::open(src)?)?;
    let read = start.elapsed();
    let start = Instant::now();
    let status = Command::new(engine)
        .args(["-limit", "thread", "4"])
        .arg(src)
        .args(["-quality", "80", "out.webp"])
        .status()?;
    if !status.success() {
        return Err(io::Error::other("ImageMagick failed"));
    }
    println!("{} {}", read.as_nanos(), start.elapsed().as_nanos());
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn rejects_short_or_renamed_inputs_and_empty_dimensions() {
        let valid = b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR\0\0\0\x02\0\0\0\x03";
        assert!(header(valid.as_slice()).is_ok());
        for cut in 0..valid.len() {
            assert!(header(&valid[..cut]).is_err());
        }
        let mut invalid = *valid;
        invalid[19] = 0;
        assert!(header(invalid.as_slice()).is_err());
        assert!(header(&b"this is not a PNG image!"[..]).is_err());
    }
}
