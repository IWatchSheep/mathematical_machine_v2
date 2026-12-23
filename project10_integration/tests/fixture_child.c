/* Labeled test-only fixture process for PROJECT-10. Not a mathematical artifact.
   argv: command --input PATH --output PATH
   Environment, test-only:
     P10_A_STATUS=absent|ok
     P10_D_STATUS=absent|ok
     P10_C_STATUS=incomplete|complete
     P10_FAIL_COMMAND=<command>
*/
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static const char *flag_value(int argc, char **argv, const char *flag) {
    int index;
    for (index = 2; index < argc - 1; index += 1) {
        if (strcmp(argv[index], flag) == 0) {
            return argv[index + 1];
        }
    }
    return NULL;
}

static uint32_t rotr(uint32_t value, int bits) {
    return (value >> bits) | (value << (32 - bits));
}

static void sha256_bytes(const unsigned char *data, size_t length, char out[65]) {
    static const uint32_t k[64] = {
        0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
        0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
        0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
        0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
        0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
        0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
        0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
        0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2
    };
    uint32_t h[8] = {
        0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,
        0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19
    };
    unsigned char block[64];
    size_t offset = 0;
    uint64_t bits = (uint64_t)length * 8;
    int done = 0;
    while (!done) {
        size_t chunk = length - offset;
        size_t i;
        uint32_t w[64];
        uint32_t a,b,c,d,e,f,g,hh;
        if (chunk >= 64) {
            memcpy(block, data + offset, 64);
            offset += 64;
        } else {
            memset(block, 0, 64);
            if (chunk) memcpy(block, data + offset, chunk);
            block[chunk] = 0x80;
            if (chunk >= 56) {
                /* process this block, then a final length block */
                for (i = 0; i < 16; i += 1) {
                    w[i] = ((uint32_t)block[i*4] << 24) | ((uint32_t)block[i*4+1] << 16)
                         | ((uint32_t)block[i*4+2] << 8) | (uint32_t)block[i*4+3];
                }
                for (i = 16; i < 64; i += 1) {
                    uint32_t s0 = rotr(w[i-15],7) ^ rotr(w[i-15],18) ^ (w[i-15] >> 3);
                    uint32_t s1 = rotr(w[i-2],17) ^ rotr(w[i-2],19) ^ (w[i-2] >> 10);
                    w[i] = w[i-16] + s0 + w[i-7] + s1;
                }
                a=h[0]; b=h[1]; c=h[2]; d=h[3]; e=h[4]; f=h[5]; g=h[6]; hh=h[7];
                for (i = 0; i < 64; i += 1) {
                    uint32_t S1 = rotr(e,6) ^ rotr(e,11) ^ rotr(e,25);
                    uint32_t ch = (e & f) ^ ((~e) & g);
                    uint32_t t1 = hh + S1 + ch + k[i] + w[i];
                    uint32_t S0 = rotr(a,2) ^ rotr(a,13) ^ rotr(a,22);
                    uint32_t maj = (a & b) ^ (a & c) ^ (b & c);
                    uint32_t t2 = S0 + maj;
                    hh=g; g=f; f=e; e=d+t1; d=c; c=b; b=a; a=t1+t2;
                }
                h[0]+=a; h[1]+=b; h[2]+=c; h[3]+=d; h[4]+=e; h[5]+=f; h[6]+=g; h[7]+=hh;
                memset(block, 0, 64);
            }
            block[56] = (unsigned char)(bits >> 56);
            block[57] = (unsigned char)(bits >> 48);
            block[58] = (unsigned char)(bits >> 40);
            block[59] = (unsigned char)(bits >> 32);
            block[60] = (unsigned char)(bits >> 24);
            block[61] = (unsigned char)(bits >> 16);
            block[62] = (unsigned char)(bits >> 8);
            block[63] = (unsigned char)bits;
            done = 1;
        }
        for (i = 0; i < 16; i += 1) {
            w[i] = ((uint32_t)block[i*4] << 24) | ((uint32_t)block[i*4+1] << 16)
                 | ((uint32_t)block[i*4+2] << 8) | (uint32_t)block[i*4+3];
        }
        for (i = 16; i < 64; i += 1) {
            uint32_t s0 = rotr(w[i-15],7) ^ rotr(w[i-15],18) ^ (w[i-15] >> 3);
            uint32_t s1 = rotr(w[i-2],17) ^ rotr(w[i-2],19) ^ (w[i-2] >> 10);
            w[i] = w[i-16] + s0 + w[i-7] + s1;
        }
        a=h[0]; b=h[1]; c=h[2]; d=h[3]; e=h[4]; f=h[5]; g=h[6]; hh=h[7];
        for (i = 0; i < 64; i += 1) {
            uint32_t S1 = rotr(e,6) ^ rotr(e,11) ^ rotr(e,25);
            uint32_t ch = (e & f) ^ ((~e) & g);
            uint32_t t1 = hh + S1 + ch + k[i] + w[i];
            uint32_t S0 = rotr(a,2) ^ rotr(a,13) ^ rotr(a,22);
            uint32_t maj = (a & b) ^ (a & c) ^ (b & c);
            uint32_t t2 = S0 + maj;
            hh=g; g=f; f=e; e=d+t1; d=c; c=b; b=a; a=t1+t2;
        }
        h[0]+=a; h[1]+=b; h[2]+=c; h[3]+=d; h[4]+=e; h[5]+=f; h[6]+=g; h[7]+=hh;
    }
    for (int i = 0; i < 8; i += 1) {
        sprintf(out + i * 8, "%08x", h[i]);
    }
    out[64] = 0;
}

static int read_file(const char *path, unsigned char **data, size_t *length) {
    FILE *handle = fopen(path, "rb");
    long size;
    if (handle == NULL) return 0;
    if (fseek(handle, 0, SEEK_END) != 0) { fclose(handle); return 0; }
    size = ftell(handle);
    if (size < 0) { fclose(handle); return 0; }
    rewind(handle);
    *data = (unsigned char *)malloc((size_t)size + 1);
    if (*data == NULL) { fclose(handle); return 0; }
    if (fread(*data, 1, (size_t)size, handle) != (size_t)size) {
        free(*data); fclose(handle); return 0;
    }
    (*data)[size] = 0;
    *length = (size_t)size;
    fclose(handle);
    return 1;
}

static int find_int(const char *text, const char *key, int *value) {
    const char *found = strstr(text, key);
    if (found == NULL) return 0;
    found += strlen(key);
    *value = atoi(found);
    return 1;
}

static int find_quoted(const char *text, const char *key, char *out, size_t cap) {
    const char *found = strstr(text, key);
    size_t i = 0;
    if (found == NULL) return 0;
    found += strlen(key);
    while (*found && *found != '"' && i + 1 < cap) {
        out[i++] = *found++;
    }
    out[i] = 0;
    return i > 0;
}

static const char *env_or(const char *name, const char *fallback) {
    const char *value = getenv(name);
    if (value == NULL || value[0] == '\0') return fallback;
    return value;
}

int main(int argc, char **argv) {
    const char *command;
    const char *input;
    const char *output;
    unsigned char *body = NULL;
    size_t length = 0;
    char digest[65];
    char token_id[32] = "t1";
    char status[16] = "ok";
    char chip_id[32] = "c1";
    char mark_id[32] = "m1";
    int seed = 0;
    int value = 0;
    FILE *out;
    const char *fail;
    if (argc < 2) return 9;
    command = argv[1];
    input = flag_value(argc, argv, "--input");
    output = flag_value(argc, argv, "--output");
    fail = getenv("P10_FAIL_COMMAND");
    if (fail != NULL && strcmp(fail, command) == 0) {
        return 0; /* missing-output: no file written */
    }
    if (input == NULL || output == NULL) return 9;
    if (!read_file(input, &body, &length)) return 9;
    sha256_bytes(body, length, digest);
    find_int((char *)body, "\"seed\":", &seed);
    find_int((char *)body, "\"value\":", &value);
    find_quoted((char *)body, "\"token_id\":\"", token_id, sizeof token_id);
    find_quoted((char *)body, "\"status\":\"", status, sizeof status);
    find_quoted((char *)body, "\"chip_id\":\"", chip_id, sizeof chip_id);
    find_quoted((char *)body, "\"mark_id\":\"", mark_id, sizeof mark_id);
    out = fopen(output, "wb");
    if (out == NULL) { free(body); return 9; }
    if (strcmp(command, "emit_a") == 0) {
        const char *token_status = env_or("P10_A_STATUS", "ok");
        fprintf(out,
            "{\"format\":\"machine_exchange\",\"format_version\":\"1.0.0\","
            "\"payload\":{\"token\":[{\"status\":\"%s\",\"token_id\":\"t1\","
            "\"type\":\"Token\",\"value\":%d}],\"type\":\"AResult\"},"
            "\"provenance\":{\"inputs\":[{\"name\":\"input.json\",\"sha256\":\"%s\"}],"
            "\"producer\":{\"artifact_version\":\"1.0.0\",\"component\":\"FA\","
            "\"interface_version\":\"1.0.0\"}},"
            "\"schema\":\"p10-test.schema\",\"schema_version\":\"1.0.0\"}",
            token_status, seed, digest);
    } else if (strcmp(command, "emit_d") == 0) {
        const char *chip_status = env_or("P10_D_STATUS", "ok");
        fprintf(out,
            "{\"format\":\"machine_exchange\",\"format_version\":\"1.0.0\","
            "\"payload\":{\"chip\":[{\"chip_id\":\"c1\",\"status\":\"%s\","
            "\"type\":\"Chip\",\"value\":%d}],\"type\":\"DResult\"},"
            "\"provenance\":{\"inputs\":[{\"name\":\"input.json\",\"sha256\":\"%s\"}],"
            "\"producer\":{\"artifact_version\":\"1.0.0\",\"component\":\"FD\","
            "\"interface_version\":\"1.0.0\"}},"
            "\"schema\":\"p10-test.schema\",\"schema_version\":\"1.0.0\"}",
            chip_status, seed, digest);
    } else if (strcmp(command, "take_b") == 0) {
        fprintf(out,
            "{\"format\":\"machine_exchange\",\"format_version\":\"1.0.0\","
            "\"payload\":{\"mark\":[{\"mark_id\":\"m1\",\"token_id\":\"%s\","
            "\"type\":\"Mark\",\"value\":%d}],\"type\":\"BResult\"},"
            "\"provenance\":{\"inputs\":[{\"name\":\"input.json\",\"sha256\":\"%s\"}],"
            "\"producer\":{\"artifact_version\":\"1.0.0\",\"component\":\"FB\","
            "\"interface_version\":\"1.0.0\"}},"
            "\"schema\":\"p10-test.schema\",\"schema_version\":\"1.0.0\"}",
            token_id, value, digest);
    } else if (strcmp(command, "join_c") == 0) {
        const char *outcome = env_or("P10_C_STATUS", "complete");
        fprintf(out,
            "{\"format\":\"machine_exchange\",\"format_version\":\"1.0.0\","
            "\"payload\":{\"outcome\":[{\"outcome_id\":\"o1\",\"status\":\"%s\","
            "\"type\":\"Outcome\"}],\"type\":\"CResult\"},"
            "\"provenance\":{\"inputs\":[{\"name\":\"input.json\",\"sha256\":\"%s\"}],"
            "\"producer\":{\"artifact_version\":\"1.0.0\",\"component\":\"FC\","
            "\"interface_version\":\"1.0.0\"}},"
            "\"schema\":\"p10-test.schema\",\"schema_version\":\"1.0.0\"}",
            outcome, digest);
    } else if (strcmp(command, "pair_e") == 0) {
        fprintf(out,
            "{\"format\":\"machine_exchange\",\"format_version\":\"1.0.0\","
            "\"payload\":{\"outcome\":[{\"outcome_id\":\"o1\",\"status\":\"complete\","
            "\"type\":\"Outcome\"}],\"type\":\"EResult\"},"
            "\"provenance\":{\"inputs\":[{\"name\":\"input.json\",\"sha256\":\"%s\"}],"
            "\"producer\":{\"artifact_version\":\"1.0.0\",\"component\":\"FE\","
            "\"interface_version\":\"1.0.0\"}},"
            "\"schema\":\"p10-test.schema\",\"schema_version\":\"1.0.0\"}",
            digest);
    } else if (strcmp(command, "opt_o") == 0) {
        fprintf(out,
            "{\"format\":\"machine_exchange\",\"format_version\":\"1.0.0\","
            "\"payload\":{\"outcome\":[{\"outcome_id\":\"o1\",\"status\":\"complete\","
            "\"type\":\"Outcome\"}],\"type\":\"OResult\"},"
            "\"provenance\":{\"inputs\":[{\"name\":\"input.json\",\"sha256\":\"%s\"}],"
            "\"producer\":{\"artifact_version\":\"1.0.0\",\"component\":\"FO\","
            "\"interface_version\":\"1.0.0\"}},"
            "\"schema\":\"p10-test.schema\",\"schema_version\":\"1.0.0\"}",
            digest);
    } else {
        fclose(out);
        free(body);
        return 9;
    }
    fclose(out);
    free(body);
    return 0;
}
