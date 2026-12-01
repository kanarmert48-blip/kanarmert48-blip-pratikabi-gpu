# pratikabi-gpu
Pratik Abi için ücretsiz görsel üretim hattı (stable-diffusion.cpp + Z-Image Turbo, CPU, GitHub Actions).
- `gen.yml`: `job` = jobs/xxx.json → her görsel paralel üretilir, artifact olarak yüklenir.
- `collect.yml`: `run_id` + `tag` → artifact'leri `results` branch'ine `results/<tag>/` altına yazar.
