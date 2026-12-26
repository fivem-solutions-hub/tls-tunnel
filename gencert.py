import datetime
import hashlib
import sys

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

N = int("b40240cc84fc1dc4787c8dbb97c130bbcc2244b29a9e1ef571ed7a059c3706a3d41cb6008ef6c74c2283c3ed24a992c5d6eed45538c8d3a94459d92fdcf752860ffdd7c95b0b32d0c0500f7e0db98af4dbfe86b23313a35fc9684384ccf0a0d37b1fb482d44fe2949b8cdaf1d8f6a8b29fac39610655617fec97a1d89fbedf62ef051e07d4daba31e186587b57b15eb261321cf5acebedccb7d7dcaedadb5deaa0e4b3d00fb2081d03b546dbdb0e06bb1f659fd5e3a92dc4c58d249e0892d4d1a3b31d07f791af47d5274a5a2197489b922e326707eb12de8834fc24fcf9e0c418c711f27a6769ada4b5d3c4172ccf93591975fe1751def5b6bcf2818d84f3c7", 16)
E = 65537
D = int("52591985b66c93bd9694fc4dce4daddaabb71d904b557cba32253e862481b3c2ecbd39b1a5b555550a1117677c372b12e0919f876113d66880014e6f2bf9e4c1b9bd19a35ec80fb619d44652173b434b62fcdc67d71febc45d221a893d2bf396eba38473b966d633bfb93f4c164238c8866d464e91942ba756f7c32d935ec157fe80fec3596b47b9edd27a02dec46d79fcba6942566171464d8c04636934e47084911a93384327eac61d54072f39ab8f1457581866a05423e5d75d5b597f7984bb07369d65e17402b0120a3e0e0ff3c54b86b9b847b6c9e7bbd417185bb52497f4e40bfe98efe70d0aa830b2675dde3a12c96da5287fb8f1dc6462443a4727b1", 16)
P = int("efa1480b40005616936f8e787be5675de428a321478082388b54054fa66a85087d76e66dd6d5a3e06f0e2d17ea8d1222abc49d43e884e93823f5c804ba8dd909be033188514954ee0063e1788951afcf346f628232f27c105d13ef820b0e74c2a9b4d5cae6976082b02db9e3cf467258d023dba7a064cddaf87a84caa51330cf", 16)
Q = int("c04e4c84bd196e6b6fba6b1dff20a48b1be7ca69739656c146ec2f6da386f95ea8a7516a5c655c26ab84c3e0dba74318240fb3da900d141b6cbbf502600e06a1bfff66cd26c65e5ce78447b518c9d4491d5ac2f5277f556b7450ef6e20437ce725c1f008e5f5a858f4b57fa0907153be1bbc6eac95c70c6dc563228690c61b89", 16)
DMP1 = int("2902a121cbc242f97a220d6ff144417c801fb44b6dc140880cd044586d52ad91d66712e8996bd6b002519ac60d0e379c57693ec0f07a4eaf9cf7e3536bd9fadafff9ebf03879245fd71140f5300b1adb8b4dc4be2399fc4190ac68c108c36098301312c3b6d311614c6586fac5ee78835a9bc86bd7b768c3a0e2d6f717694161", 16)
DMQ1 = int("17887d6cb1076fafce186e0b59b150f18514b47c7b1ca6b93848a6f52fd1d0aa78d120f177252045cb2f9018f04863b98c902f5e4bca8def5d3b131c9b4c9c1b2737c608ccf9f18a44fab71bbe50d49dadedf175b6c3aa5c5ffb97914e7973cb859f5a147cafb74e4b83fa7e57aec6a4b918322304a13b3023bba1f9fdb580a1", 16)
IQMP = int("1a68855ac2848fbc2a2f6c1f7dd3de4169facdebddfd66bbf71a2fb9b3d660474890fdcda928eb91fb7433e7fd781cdc50306d7430695ff0c787a81f6b4a497aa019357173d2a1e25a8c7f4a84ce79b49d31c4dfda22d4096300f4e6931757fcdb6e47474e0d7daae1d613b20f133333dfbc936fddadd9cafa949b9da845f611", 16)

SNI = "moa.gov.eg"
SERIAL = 0x4D4F410000000001
NOT_BEFORE = datetime.datetime(2026, 1, 1, tzinfo=datetime.timezone.utc)
NOT_AFTER = datetime.datetime(2046, 1, 1, tzinfo=datetime.timezone.utc)


def build():
    pub = rsa.RSAPublicNumbers(E, N)
    key = rsa.RSAPrivateNumbers(P, Q, D, DMP1, DMQ1, IQMP, pub).private_key()
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, SNI)])
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(SERIAL)
        .not_valid_before(NOT_BEFORE)
        .not_valid_after(NOT_AFTER)
        .add_extension(x509.SubjectAlternativeName([x509.DNSName(SNI)]), critical=False)
        .sign(key, hashes.SHA256())
    )
    return key, cert


def main():
    cert_path = sys.argv[1] if len(sys.argv) > 1 else "/etc/xray/fullchain.pem"
    key_path = sys.argv[2] if len(sys.argv) > 2 else "/etc/xray/privkey.pem"
    key, cert = build()
    cert_pem = cert.public_bytes(serialization.Encoding.PEM)
    key_pem = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    )
    with open(cert_path, "wb") as f:
        f.write(cert_pem)
    with open(key_path, "wb") as f:
        f.write(key_pem)
    der = cert.public_bytes(serialization.Encoding.DER)
    print("PIN=" + hashlib.sha256(der).hexdigest())


if __name__ == "__main__":
    main()
