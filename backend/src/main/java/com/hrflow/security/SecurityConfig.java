package com.hrflow.security;

import java.time.Instant;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.security.authorization.AuthenticatedAuthorizationManager;
import org.springframework.security.authorization.AuthorityAuthorizationManager;
import org.springframework.security.authorization.AuthorizationManager;
import org.springframework.security.authorization.AuthorizationManagers;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.access.intercept.RequestAuthorizationContext;
import org.springframework.security.web.authentication.UsernamePasswordAuthenticationFilter;

/** 401 khi thiếu/hỏng token, 403 khi không đủ quyền; thân lỗi theo ApiError (DEC-01). */
@Configuration
public class SecurityConfig {

    private static final AuthorizationManager<RequestAuthorizationContext> NOT_KIOSK = AuthorizationManagers.allOf(
            AuthenticatedAuthorizationManager.authenticated(),
            AuthorizationManagers.not(AuthorityAuthorizationManager.hasRole("KIOSK")));

    private final JwtAuthenticationFilter jwtFilter;

    public SecurityConfig(JwtAuthenticationFilter jwtFilter) {
        this.jwtFilter = jwtFilter;
    }

    @Bean
    public SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {
        http
                .cors(Customizer.withDefaults())
                .csrf(csrf -> csrf.disable())
                .sessionManagement(s -> s.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                .formLogin(f -> f.disable())
                .httpBasic(b -> b.disable())
                .exceptionHandling(e -> e
                        .authenticationEntryPoint((req, res, ex) -> write(res, 401, "UNAUTHORIZED",
                                "Chưa đăng nhập hoặc token không hợp lệ"))
                        .accessDeniedHandler((req, res, ex) -> write(res, 403, "FORBIDDEN",
                                "Bạn không có quyền thực hiện thao tác này")))
                .authorizeHttpRequests(auth -> auth
                        .requestMatchers(HttpMethod.OPTIONS, "/**").permitAll()
                        .requestMatchers("/actuator/health", "/api/v1/health", "/api/v1/auth/login",
                                "/swagger-ui/**", "/swagger-ui.html", "/v3/api-docs/**").permitAll()
                        // Máy chấm công tại quầy (tài khoản thiết bị KIOSK) chỉ gọi được nhóm /kiosk/** (PM-22 cho chiều ngược lại)
                        .requestMatchers("/api/v1/kiosk/**").hasRole("KIOSK")
                        .requestMatchers("/api/v1/auth/**").authenticated()
                        // Từ chối sớm (trước cả bước kiểm tra dữ liệu): các thao tác ghi chỉ dành cho HR hoặc Admin.
                        // Service vẫn kiểm tra lại quyền chi tiết (phòng thủ nhiều lớp).
                        .requestMatchers(HttpMethod.POST, "/api/v1/employees", "/api/v1/departments", "/api/v1/contracts",
                                "/api/v1/holidays", "/api/v1/attendance-points", "/api/v1/leave-balances/adjust",
                                "/api/v1/income-items", "/api/v1/parameters", "/api/v1/tax-brackets").hasRole("HR")
                        .requestMatchers(HttpMethod.PUT, "/api/v1/tax-brackets").hasRole("HR")
                        .requestMatchers(HttpMethod.POST, "/api/v1/accounts", "/api/v1/grants").hasRole("ADMIN")
                        // Mọi API khác: đã đăng nhập VÀ không phải KIOSK (PM-21)
                        .anyRequest().access(NOT_KIOSK))
                .addFilterBefore(jwtFilter, UsernamePasswordAuthenticationFilter.class);
        return http.build();
    }

    @Bean
    public PasswordEncoder passwordEncoder() {
        return new BCryptPasswordEncoder();
    }

    private static void write(jakarta.servlet.http.HttpServletResponse res, int status, String code, String message)
            throws java.io.IOException {
        res.setStatus(status);
        res.setContentType(MediaType.APPLICATION_JSON_VALUE);
        res.setCharacterEncoding("UTF-8");
        res.getWriter().write("{\"code\":\"" + code + "\",\"message\":\"" + message + "\",\"timestamp\":\""
                + Instant.now() + "\"}");
    }
}
